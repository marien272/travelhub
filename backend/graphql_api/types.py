import graphene
from django.contrib.auth import get_user_model
from graphene.types.generic import GenericScalar
from graphene_django import DjangoObjectType

from trips import services
from trips.models import Activity, Destination, Participation, Trip

User = get_user_model()


class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = ("id", "username", "first_name", "last_name")


class MeType(DjangoObjectType):
    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name", "bio", "date_joined")


class ParticipationType(DjangoObjectType):
    role_label = graphene.String()

    class Meta:
        model = Participation
        fields = ("id", "trip", "user", "role", "joined_at")

    def resolve_role_label(self, info):
        return self.get_role_display()


class ActivityType(DjangoObjectType):
    category_label = graphene.String()

    class Meta:
        model = Activity
        fields = ("id", "destination", "name", "description", "category", "date", "start_time", "cost", "created_at")

    def resolve_category_label(self, info):
        return self.get_category_display()


class DestinationType(DjangoObjectType):
    activities_count = graphene.Int()
    total_cost = graphene.Decimal()

    class Meta:
        model = Destination
        fields = (
            "id", "trip", "city", "country", "country_code", "arrival_date", "departure_date",
            "latitude", "longitude", "notes", "image_url", "activities", "created_at",
        )

    def resolve_activities(self, info):
        return self.activities.all()

    def resolve_activities_count(self, info):
        if hasattr(self, "activities_count"):
            return self.activities_count
        return self.activities.count()

    def resolve_total_cost(self, info):
        if hasattr(self, "total_cost"):
            return self.total_cost
        return Activity.objects.filter(destination=self).aggregate(total=services.money_sum("cost"))["total"]


class TripType(DjangoObjectType):
    status_label = graphene.String()
    my_role = graphene.String()
    duration_days = graphene.Int()
    destinations_count = graphene.Int()
    activities_count = graphene.Int()
    total_cost = graphene.Decimal()
    remaining_budget = graphene.Decimal()

    class Meta:
        model = Trip
        fields = (
            "id", "title", "description", "start_date", "end_date", "status", "budget", "cover_image_url", "owner",
            "destinations", "participations", "created_at", "updated_at",
        )

    def resolve_destinations(self, info):
        return self.destinations.all()

    def resolve_participations(self, info):
        return self.participations.select_related("user")

    def resolve_status_label(self, info):
        return self.get_status_display()

    def resolve_my_role(self, info):
        return self.role_of(info.context.user)

    def resolve_duration_days(self, info):
        return (self.end_date - self.start_date).days + 1

    def resolve_destinations_count(self, info):
        if hasattr(self, "destinations_count"):
            return self.destinations_count
        return self.destinations.count()

    def resolve_activities_count(self, info):
        if hasattr(self, "activities_count"):
            return self.activities_count
        return Activity.objects.filter(destination__trip=self).count()

    def resolve_total_cost(self, info):
        if hasattr(self, "total_cost"):
            return self.total_cost
        return Activity.objects.filter(destination__trip=self).aggregate(total=services.money_sum("cost"))["total"]

    def resolve_remaining_budget(self, info):
        if self.budget is None:
            return None
        return self.budget - TripType.resolve_total_cost(self, info)


class ContinentType(graphene.ObjectType):
    code = graphene.String()
    name = graphene.String()


class LanguageType(graphene.ObjectType):
    code = graphene.String()
    name = graphene.String()
    native = graphene.String()


class CountryInfoType(graphene.ObjectType):
    code = graphene.String()
    name = graphene.String()
    native_name = graphene.String()
    capital = graphene.String()
    emoji = graphene.String()
    phone_prefix = graphene.String()
    continent = graphene.Field(ContinentType)
    currency = graphene.String()
    currencies = graphene.List(graphene.String)
    languages = graphene.List(LanguageType)


class LocationType(graphene.ObjectType):
    name = graphene.String()
    latitude = graphene.Float()
    longitude = graphene.Float()
    country = graphene.String()
    country_code = graphene.String()
    region = graphene.String()
    timezone = graphene.String()
    population = graphene.Int()
    source = graphene.String()


class CurrentWeatherType(graphene.ObjectType):
    time = graphene.String()
    temperature = graphene.Float()
    feels_like = graphene.Float()
    humidity = graphene.Float()
    precipitation = graphene.Float()
    wind_speed = graphene.Float()
    weather_code = graphene.Int()
    conditions = graphene.String()


class DailyWeatherType(graphene.ObjectType):
    date = graphene.String()
    conditions = graphene.String()
    weather_code = graphene.Int()
    temperature_max = graphene.Float()
    temperature_min = graphene.Float()
    precipitation = graphene.Float()
    precipitation_probability = graphene.Float()
    wind_speed_max = graphene.Float()


class WeatherType(graphene.ObjectType):
    timezone = graphene.String()
    period = graphene.String()
    note = graphene.String()
    units = GenericScalar()
    current = graphene.Field(CurrentWeatherType)
    daily = graphene.List(DailyWeatherType)


class DestinationDetailsType(graphene.ObjectType):
    destination = graphene.Field(DestinationType)
    location = graphene.Field(LocationType)
    weather = graphene.Field(WeatherType)
    country = graphene.Field(CountryInfoType)
    summary = GenericScalar()
    sources = GenericScalar()
    errors = GenericScalar()


class FieldErrorType(graphene.ObjectType):
    field = graphene.String()
    messages = graphene.List(graphene.String)
