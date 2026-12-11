from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from accounts.serializers import PublicUserSerializer

from . import services, validators
from .models import Activity, Destination, Participation, Trip
from .permissions import can_write

User = get_user_model()


def raise_if(errors):
    if errors:
        raise serializers.ValidationError(errors)


class VisibleTripField(serializers.PrimaryKeyRelatedField):
    def get_queryset(self):
        return services.trips_visible_to(self.context["request"].user)


class VisibleDestinationField(serializers.PrimaryKeyRelatedField):
    def get_queryset(self):
        user = self.context["request"].user
        return Destination.objects.filter(trip__in=services.trips_visible_to(user)).select_related("trip")


class ActivitySerializer(serializers.ModelSerializer):
    destination = VisibleDestinationField()
    trip = serializers.IntegerField(source="destination.trip_id", read_only=True)
    category_label = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Activity
        fields = [
            "id", "destination", "trip", "name", "description", "category", "category_label",
            "date", "start_time", "cost", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_destination(self, destination):
        if self.instance and destination != self.instance.destination:
            raise serializers.ValidationError("Une activité ne peut pas changer de destination.")
        if not can_write(self.context["request"].user, destination.trip):
            raise PermissionDenied("Vous ne pouvez pas modifier ce voyage.")
        return destination

    def validate(self, attrs):
        destination = attrs.get("destination") or self.instance.destination
        date = attrs.get("date", getattr(self.instance, "date", None))
        raise_if(validators.check_activity_in_destination(destination, date))
        return attrs


class NestedActivitySerializer(serializers.ModelSerializer):
    category_label = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Activity
        fields = ["id", "name", "description", "category", "category_label", "date", "start_time", "cost"]
        read_only_fields = ["id"]


class DestinationSerializer(serializers.ModelSerializer):
    trip = VisibleTripField()
    activities_count = serializers.IntegerField(read_only=True, required=False)
    total_cost = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True, required=False)

    class Meta:
        model = Destination
        fields = [
            "id", "trip", "city", "country", "country_code", "arrival_date", "departure_date",
            "latitude", "longitude", "notes", "image_url", "activities_count", "total_cost", "created_at",
        ]
        read_only_fields = ["id", "country_code", "latitude", "longitude", "created_at"]

    def validate_trip(self, trip):
        if self.instance and trip != self.instance.trip:
            raise serializers.ValidationError("Une destination ne peut pas changer de voyage.")
        if not can_write(self.context["request"].user, trip):
            raise PermissionDenied("Vous ne pouvez pas modifier ce voyage.")
        return trip

    def validate(self, attrs):
        trip = attrs.get("trip") or self.instance.trip
        arrival = attrs.get("arrival_date", getattr(self.instance, "arrival_date", None))
        departure = attrs.get("departure_date", getattr(self.instance, "departure_date", None))
        errors = validators.check_date_range(arrival, departure, "arrival_date", "departure_date", "destination")
        errors.update(validators.check_destination_in_trip(trip, arrival, departure))
        if self.instance:
            errors.update(validators.check_destination_contains_activities(self.instance, arrival, departure))
        raise_if(errors)
        city_changed = self.instance and (
            attrs.get("city", self.instance.city) != self.instance.city
            or attrs.get("country", self.instance.country) != self.instance.country
        )
        if city_changed:
            attrs.update(latitude=None, longitude=None, country_code="")
        return attrs


class DestinationDetailSerializer(DestinationSerializer):
    activities = NestedActivitySerializer(many=True, read_only=True)

    class Meta(DestinationSerializer.Meta):
        fields = DestinationSerializer.Meta.fields + ["activities"]


class ParticipationSerializer(serializers.ModelSerializer):
    trip = VisibleTripField()
    user = PublicUserSerializer(read_only=True)
    username = serializers.SlugRelatedField(
        slug_field="username", queryset=User.objects.filter(is_active=True), write_only=True, source="new_user"
    )
    role_label = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = Participation
        fields = ["id", "trip", "user", "username", "role", "role_label", "joined_at"]
        read_only_fields = ["id", "joined_at"]

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None:
            fields["trip"].read_only = True
            fields["username"].read_only = True
        return fields

    def validate_role(self, role):
        if role == Participation.Role.OWNER:
            raise serializers.ValidationError("Utilisez l'action de transfert pour changer de propriétaire.")
        return role

    def validate(self, attrs):
        if self.instance:
            if self.instance.role == Participation.Role.OWNER:
                raise serializers.ValidationError("Le rôle du propriétaire ne peut pas être modifié ici.")
            return attrs
        trip = attrs["trip"]
        if trip.owner_id != self.context["request"].user.id:
            raise PermissionDenied("Seul le propriétaire du voyage peut ajouter des participants.")
        if trip.participations.filter(user=attrs["new_user"]).exists():
            raise serializers.ValidationError({"username": "Cet utilisateur participe déjà à ce voyage."})
        return attrs

    def create(self, validated_data):
        validated_data["user"] = validated_data.pop("new_user")
        return super().create(validated_data)


class ItineraryActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Activity
        fields = ["name", "description", "category", "date", "start_time", "cost"]


class ItineraryDestinationSerializer(serializers.ModelSerializer):
    activities = ItineraryActivitySerializer(many=True, required=False)

    class Meta:
        model = Destination
        fields = ["city", "country", "arrival_date", "departure_date", "notes", "activities"]


class TripSerializer(serializers.ModelSerializer):
    owner = PublicUserSerializer(read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    my_role = serializers.SerializerMethodField()
    duration_days = serializers.SerializerMethodField()
    destinations_count = serializers.IntegerField(read_only=True, required=False)
    activities_count = serializers.IntegerField(read_only=True, required=False)
    total_cost = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True, required=False)
    itinerary = ItineraryDestinationSerializer(many=True, write_only=True, required=False)

    class Meta:
        model = Trip
        fields = [
            "id", "title", "description", "start_date", "end_date", "duration_days", "status",
            "status_label", "budget", "owner", "my_role", "destinations_count", "activities_count",
            "total_cost", "cover_image_url", "itinerary", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_my_role(self, trip):
        return trip.role_of(self.context["request"].user)

    def get_duration_days(self, trip):
        return (trip.end_date - trip.start_date).days + 1

    def validate(self, attrs):
        if self.instance and "itinerary" in attrs:
            raise serializers.ValidationError({"itinerary": "L'itinéraire n'est accepté qu'à la création."})
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        errors = validators.check_date_range(start, end, "start_date", "end_date", "voyage")
        if self.instance:
            errors.update(validators.check_trip_contains_children(self.instance, start, end))
        raise_if(errors)
        if not errors and "itinerary" in attrs:
            self._validate_itinerary(Trip(start_date=start, end_date=end), attrs["itinerary"])
        return attrs

    def _validate_itinerary(self, trip, itinerary):
        errors = {}
        for index, item in enumerate(itinerary):
            destination_errors = validators.check_date_range(
                item["arrival_date"], item["departure_date"], "arrival_date", "departure_date", "destination"
            )
            destination_errors.update(
                validators.check_destination_in_trip(trip, item["arrival_date"], item["departure_date"])
            )
            if not destination_errors:
                destination = Destination(arrival_date=item["arrival_date"], departure_date=item["departure_date"])
                for activity_index, activity in enumerate(item.get("activities", [])):
                    activity_errors = validators.check_activity_in_destination(destination, activity["date"])
                    if activity_errors:
                        destination_errors[f"activities[{activity_index}]"] = activity_errors
            if destination_errors:
                errors[f"itinerary[{index}]"] = destination_errors
        raise_if(errors)

    def create(self, validated_data):
        return services.create_trip(owner=self.context["request"].user, **validated_data)


class TripDetailSerializer(TripSerializer):
    destinations = DestinationDetailSerializer(many=True, read_only=True)
    participations = ParticipationSerializer(many=True, read_only=True)

    class Meta(TripSerializer.Meta):
        fields = TripSerializer.Meta.fields + ["destinations", "participations"]


class DuplicateTripSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=150, required=False)
    start_date = serializers.DateField(required=False)


class TransferOwnershipSerializer(serializers.Serializer):
    username = serializers.SlugRelatedField(slug_field="username", queryset=User.objects.filter(is_active=True))
