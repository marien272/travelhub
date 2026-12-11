import graphene
from django.db.models import Prefetch, Q
from graphql import GraphQLError

from integrations import countries
from integrations.exceptions import ExternalAPIError
from integrations.aggregator import build_destination_details
from trips import services
from trips.filters import ActivityFilter, DestinationFilter, TripFilter
from trips.models import Destination

from .types import (
    ActivityType,
    CountryInfoType,
    DestinationDetailsType,
    DestinationType,
    MeType,
    ParticipationType,
    TripType,
)
from .utils import (
    get_or_error,
    require_user,
    visible_activities,
    visible_destinations,
    visible_participations,
    visible_trips,
)

TRIP_ORDERING = {"start_date", "end_date", "title", "created_at", "budget", "total_cost", "destinations_count"}
ACTIVITY_ORDERING = {"date", "cost", "name", "category", "start_time"}
MAX_PAGE_SIZE = 100


def apply_ordering(queryset, order_by, allowed, default):
    if not order_by:
        return queryset.order_by(*default)
    if order_by.lstrip("-") not in allowed:
        raise GraphQLError(f"Tri invalide. Valeurs permises : {', '.join(sorted(allowed))} (préfixe « - » pour inverser).")
    return queryset.order_by(order_by)


def paginate(queryset, limit, offset):
    offset = max(offset or 0, 0)
    limit = min(max(limit or MAX_PAGE_SIZE, 1), MAX_PAGE_SIZE)
    return queryset[offset:offset + limit]


def filter_data(**kwargs):
    data = {}
    for key, value in kwargs.items():
        if value is None:
            continue
        data[key] = [str(v) for v in value] if isinstance(value, list) else str(value)
    return data


class MultiValueData(dict):
    def getlist(self, key):
        value = self.get(key, [])
        return value if isinstance(value, list) else [value]


class Query(graphene.ObjectType):
    me = graphene.Field(MeType)

    trips = graphene.List(
        graphene.NonNull(TripType),
        status=graphene.List(graphene.String),
        search=graphene.String(),
        start_after=graphene.Date(),
        start_before=graphene.Date(),
        country=graphene.String(),
        owned=graphene.Boolean(),
        order_by=graphene.String(),
        limit=graphene.Int(),
        offset=graphene.Int(),
    )
    trip = graphene.Field(TripType, id=graphene.ID(required=True))

    destinations = graphene.List(
        graphene.NonNull(DestinationType),
        trip_id=graphene.ID(),
        city=graphene.String(),
        country=graphene.String(),
        limit=graphene.Int(),
        offset=graphene.Int(),
    )
    destination = graphene.Field(DestinationType, id=graphene.ID(required=True))
    destination_details = graphene.Field(DestinationDetailsType, id=graphene.ID(required=True))

    activities = graphene.List(
        graphene.NonNull(ActivityType),
        destination_id=graphene.ID(),
        trip_id=graphene.ID(),
        category=graphene.List(graphene.String),
        date_after=graphene.Date(),
        date_before=graphene.Date(),
        min_cost=graphene.Decimal(),
        max_cost=graphene.Decimal(),
        order_by=graphene.String(),
        limit=graphene.Int(),
        offset=graphene.Int(),
    )
    activity = graphene.Field(ActivityType, id=graphene.ID(required=True))

    participations = graphene.List(graphene.NonNull(ParticipationType), trip_id=graphene.ID(required=True))

    country_info = graphene.Field(CountryInfoType, code=graphene.String(required=True))

    def resolve_me(self, info):
        return require_user(info)

    def resolve_trips(self, info, search=None, order_by=None, limit=None, offset=None, **filters):
        queryset = services.with_trip_totals(visible_trips(info).select_related("owner")).prefetch_related(
            Prefetch("destinations", queryset=Destination.objects.prefetch_related("activities"))
        )
        data = MultiValueData(filter_data(**filters))
        filterset = TripFilter(data, queryset=queryset, request=info.context)
        if not filterset.is_valid():
            raise GraphQLError(f"Filtres invalides : {dict(filterset.errors)}")
        queryset = filterset.qs
        if search:
            queryset = queryset.filter(Q(title__icontains=search) | Q(description__icontains=search))
        queryset = apply_ordering(queryset, order_by, TRIP_ORDERING, ["start_date"])
        return paginate(queryset, limit, offset)

    def resolve_trip(self, info, id):
        queryset = services.with_trip_totals(visible_trips(info).select_related("owner"))
        return get_or_error(queryset, id, "Voyage")

    def resolve_destinations(self, info, trip_id=None, limit=None, offset=None, **filters):
        queryset = services.with_destination_totals(visible_destinations(info))
        data = MultiValueData(filter_data(trip=trip_id, **filters))
        filterset = DestinationFilter(data, queryset=queryset)
        if not filterset.is_valid():
            raise GraphQLError(f"Filtres invalides : {dict(filterset.errors)}")
        return paginate(filterset.qs.order_by("arrival_date"), limit, offset)

    def resolve_destination(self, info, id):
        return get_or_error(services.with_destination_totals(visible_destinations(info)), id, "Destination")

    def resolve_destination_details(self, info, id):
        destination = get_or_error(visible_destinations(info), id, "Destination")
        details = build_destination_details(destination, internal_data=None)
        details["destination"] = destination
        return details

    def resolve_activities(self, info, destination_id=None, trip_id=None, order_by=None, limit=None, offset=None, **filters):
        data = MultiValueData(filter_data(destination=destination_id, trip=trip_id, **filters))
        filterset = ActivityFilter(data, queryset=visible_activities(info))
        if not filterset.is_valid():
            raise GraphQLError(f"Filtres invalides : {dict(filterset.errors)}")
        queryset = apply_ordering(filterset.qs, order_by, ACTIVITY_ORDERING, ["date", "start_time"])
        return paginate(queryset, limit, offset)

    def resolve_activity(self, info, id):
        return get_or_error(visible_activities(info), id, "Activité")

    def resolve_participations(self, info, trip_id):
        return visible_participations(info).filter(trip_id=trip_id)

    def resolve_country_info(self, info, code):
        require_user(info)
        try:
            return countries.get_country(code)
        except ExternalAPIError as error:
            raise GraphQLError(str(error.detail))
