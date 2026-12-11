from django.db.models import Count, Prefetch
from drf_yasg.utils import swagger_auto_schema
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from integrations.aggregator import build_destination_details

from . import services
from .filters import ActivityFilter, DestinationFilter, TripFilter
from .models import Activity, Destination, Participation, Trip
from .permissions import ParticipationPermission, TripRolePermission, is_owner
from .serializers import (
    ActivitySerializer,
    DestinationDetailSerializer,
    DestinationSerializer,
    DuplicateTripSerializer,
    ParticipationSerializer,
    TransferOwnershipSerializer,
    TripDetailSerializer,
    TripSerializer,
)

money_sum = services.money_sum


class TripViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, TripRolePermission]
    filterset_class = TripFilter
    search_fields = ["title", "description"]
    ordering_fields = [
        "start_date", "end_date", "title", "created_at", "budget",
        "total_cost", "destinations_count", "activities_count",
    ]
    ordering = ["start_date"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Trip.objects.none()
        queryset = services.with_trip_totals(services.trips_visible_to(self.request.user).select_related("owner"))
        if self.action == "retrieve":
            queryset = queryset.prefetch_related(
                Prefetch(
                    "destinations",
                    queryset=services.with_destination_totals(Destination.objects.all()).prefetch_related("activities"),
                ),
                Prefetch("participations", queryset=Participation.objects.select_related("user")),
            )
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return TripDetailSerializer
        return TripSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        trip = serializer.save()
        output = self.get_serializer(self.get_queryset().get(pk=trip.pk))
        return Response(output.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        queryset = TripFilter(request.GET, queryset=services.trips_visible_to(request.user), request=request).qs
        by_status = queryset.values("status").annotate(total=Count("id")).order_by("status")
        activities = Activity.objects.filter(destination__trip__in=queryset)
        return Response(
            {
                "trips": queryset.count(),
                "owned": queryset.filter(owner=request.user).count(),
                "by_status": {row["status"]: row["total"] for row in by_status},
                "destinations": Destination.objects.filter(trip__in=queryset).count(),
                "activities": activities.count(),
                "total_cost": activities.aggregate(total=money_sum("cost"))["total"],
                "top_countries": list(
                    Destination.objects.filter(trip__in=queryset)
                    .values("country")
                    .annotate(visits=Count("id"))
                    .order_by("-visits", "country")[:5]
                ),
            }
        )

    @action(detail=True, methods=["get"])
    def summary(self, request, pk=None):
        trip = self.get_object()
        activities = Activity.objects.filter(destination__trip=trip)
        total = activities.aggregate(total=money_sum("cost"))["total"]
        by_category = (
            activities.values("category")
            .annotate(count=Count("id"), cost=money_sum("cost"))
            .order_by("-cost")
        )
        by_destination = trip.destinations.annotate(
            count=Count("activities"), cost=money_sum("activities__cost")
        ).values("id", "city", "country", "arrival_date", "departure_date", "count", "cost")
        return Response(
            {
                "trip": trip.id,
                "title": trip.title,
                "duration_days": (trip.end_date - trip.start_date).days + 1,
                "budget": trip.budget,
                "total_cost": total,
                "remaining_budget": trip.budget - total if trip.budget is not None else None,
                "over_budget": trip.budget is not None and total > trip.budget,
                "participants": trip.participations.count(),
                "by_category": [
                    {**row, "label": Activity.Category(row["category"]).label} for row in by_category
                ],
                "by_destination": list(by_destination),
            }
        )

    @swagger_auto_schema(request_body=DuplicateTripSerializer, responses={201: TripSerializer})
    @action(detail=True, methods=["post"])
    def duplicate(self, request, pk=None):
        trip = self.get_object()
        params = DuplicateTripSerializer(data=request.data)
        params.is_valid(raise_exception=True)
        copy = services.duplicate_trip(
            trip,
            request.user,
            new_start_date=params.validated_data.get("start_date"),
            title=params.validated_data.get("title"),
        )
        output = TripSerializer(self.get_queryset().get(pk=copy.pk), context=self.get_serializer_context())
        return Response(output.data, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(request_body=TransferOwnershipSerializer, responses={200: TripSerializer})
    @action(detail=True, methods=["post"], url_path="transfer-ownership")
    def transfer_ownership(self, request, pk=None):
        trip = self.get_object()
        if not is_owner(request.user, trip):
            raise PermissionDenied("Seul le propriétaire peut transférer le voyage.")
        params = TransferOwnershipSerializer(data=request.data)
        params.is_valid(raise_exception=True)
        new_owner = params.validated_data["username"]
        if not trip.participations.filter(user=new_owner).exists():
            return Response(
                {"username": "Le nouveau propriétaire doit déjà participer au voyage."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        services.transfer_ownership(trip, new_owner)
        output = TripSerializer(self.get_queryset().get(pk=trip.pk), context=self.get_serializer_context())
        return Response(output.data)


class DestinationViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, TripRolePermission]
    filterset_class = DestinationFilter
    search_fields = ["city", "country", "notes"]
    ordering_fields = ["arrival_date", "departure_date", "city", "country", "total_cost", "activities_count"]
    ordering = ["arrival_date"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Destination.objects.none()
        queryset = services.with_destination_totals(
            Destination.objects.filter(trip__in=services.trips_visible_to(self.request.user)).select_related("trip")
        )
        if self.action in ("retrieve", "details"):
            queryset = queryset.prefetch_related("activities")
        return queryset

    def get_serializer_class(self):
        if self.action in ("retrieve", "details"):
            return DestinationDetailSerializer
        return DestinationSerializer

    @action(detail=True, methods=["get"])
    def details(self, request, pk=None):
        destination = self.get_object()
        internal = self.get_serializer(destination).data
        return Response(build_destination_details(destination, internal))


class ActivityViewSet(viewsets.ModelViewSet):
    serializer_class = ActivitySerializer
    permission_classes = [IsAuthenticated, TripRolePermission]
    filterset_class = ActivityFilter
    search_fields = ["name", "description"]
    ordering_fields = ["date", "start_time", "cost", "name", "category"]
    ordering = ["date", "start_time"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Activity.objects.none()
        return Activity.objects.filter(
            destination__trip__in=services.trips_visible_to(self.request.user)
        ).select_related("destination__trip")


class ParticipationViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ParticipationSerializer
    permission_classes = [IsAuthenticated, ParticipationPermission]
    filterset_fields = ["trip", "role"]
    search_fields = ["user__username", "trip__title"]
    ordering_fields = ["joined_at", "role"]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Participation.objects.none()
        return Participation.objects.filter(
            trip__in=services.trips_visible_to(self.request.user)
        ).select_related("trip", "user")

    def perform_destroy(self, instance):
        if instance.role == Participation.Role.OWNER:
            raise PermissionDenied("Le propriétaire ne peut pas être retiré de son voyage.")
        instance.delete()
