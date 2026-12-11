import graphene
from django.contrib.auth import authenticate
from graphql import GraphQLError
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.serializers import RegisterSerializer
from trips import services
from trips.models import Participation
from trips.permissions import can_write, is_owner
from trips.serializers import ActivitySerializer, DestinationSerializer, ParticipationSerializer, TripSerializer

from .types import ActivityType, DestinationType, FieldErrorType, MeType, ParticipationType, TripType
from .utils import (
    clean_input,
    get_or_error,
    require_user,
    save_with_serializer,
    visible_activities,
    visible_destinations,
    visible_participations,
    visible_trips,
)


class ActivityInput(graphene.InputObjectType):
    name = graphene.String()
    description = graphene.String()
    category = graphene.String()
    date = graphene.Date()
    start_time = graphene.Time()
    cost = graphene.Decimal()


class ItineraryInput(graphene.InputObjectType):
    city = graphene.String(required=True)
    country = graphene.String(required=True)
    arrival_date = graphene.Date(required=True)
    departure_date = graphene.Date(required=True)
    notes = graphene.String()
    activities = graphene.List(graphene.NonNull(ActivityInput))


class TripInput(graphene.InputObjectType):
    title = graphene.String()
    description = graphene.String()
    start_date = graphene.Date()
    end_date = graphene.Date()
    status = graphene.String()
    budget = graphene.Decimal()
    cover_image_url = graphene.String()


class DestinationInput(graphene.InputObjectType):
    trip_id = graphene.ID()
    city = graphene.String()
    country = graphene.String()
    arrival_date = graphene.Date()
    departure_date = graphene.Date()
    notes = graphene.String()
    image_url = graphene.String()


class ActivityMutationInput(ActivityInput):
    destination_id = graphene.ID()


def to_plain(data):
    if isinstance(data, list):
        return [to_plain(item) for item in data]
    if isinstance(data, dict):
        return {key: to_plain(value) for key, value in data.items() if value is not None}
    return data


class TokenAuth(graphene.Mutation):
    class Arguments:
        username = graphene.String(required=True)
        password = graphene.String(required=True)

    access = graphene.String()
    refresh = graphene.String()
    user = graphene.Field(MeType)

    def mutate(self, info, username, password):
        user = authenticate(info.context, username=username, password=password)
        if user is None or not user.is_active:
            raise GraphQLError("Identifiants invalides.")
        refresh = RefreshToken.for_user(user)
        return TokenAuth(access=str(refresh.access_token), refresh=str(refresh), user=user)


class RefreshAccessToken(graphene.Mutation):
    class Arguments:
        refresh = graphene.String(required=True)

    access = graphene.String()

    def mutate(self, info, refresh):
        try:
            return RefreshAccessToken(access=str(RefreshToken(refresh).access_token))
        except TokenError:
            raise GraphQLError("Jeton de rafraîchissement invalide ou expiré.")


class Register(graphene.Mutation):
    class Arguments:
        username = graphene.String(required=True)
        email = graphene.String(required=True)
        password = graphene.String(required=True)
        first_name = graphene.String()
        last_name = graphene.String()

    user = graphene.Field(MeType)
    errors = graphene.List(FieldErrorType)

    def mutate(self, info, **data):
        data["password_confirm"] = data["password"]
        user, errors = save_with_serializer(RegisterSerializer, info, to_plain(data))
        return Register(user=user, errors=errors)


class CreateTrip(graphene.Mutation):
    class Arguments:
        input = TripInput(required=True)
        itinerary = graphene.List(graphene.NonNull(ItineraryInput))

    trip = graphene.Field(TripType)
    errors = graphene.List(FieldErrorType)

    def mutate(self, info, input, itinerary=None):
        require_user(info)
        data = to_plain(dict(input))
        if itinerary:
            data["itinerary"] = to_plain([dict(item, activities=[dict(a) for a in item.activities or []]) for item in itinerary])
        trip, errors = save_with_serializer(TripSerializer, info, data)
        return CreateTrip(trip=trip, errors=errors)


class UpdateTrip(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        input = TripInput(required=True)

    trip = graphene.Field(TripType)
    errors = graphene.List(FieldErrorType)

    def mutate(self, info, id, input):
        trip = get_or_error(visible_trips(info), id, "Voyage")
        if not can_write(info.context.user, trip):
            raise GraphQLError("Vous n'avez pas le droit de modifier ce voyage.")
        trip, errors = save_with_serializer(TripSerializer, info, clean_input(input), instance=trip, partial=True)
        return UpdateTrip(trip=trip, errors=errors)


class DeleteTrip(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    def mutate(self, info, id):
        trip = get_or_error(visible_trips(info), id, "Voyage")
        if not is_owner(info.context.user, trip):
            raise GraphQLError("Seul le propriétaire peut supprimer ce voyage.")
        trip.delete()
        return DeleteTrip(ok=True)


class DuplicateTrip(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        title = graphene.String()
        start_date = graphene.Date()

    trip = graphene.Field(TripType)

    def mutate(self, info, id, title=None, start_date=None):
        trip = get_or_error(visible_trips(info), id, "Voyage")
        copy = services.duplicate_trip(trip, info.context.user, new_start_date=start_date, title=title)
        return DuplicateTrip(trip=copy)


class CreateDestination(graphene.Mutation):
    class Arguments:
        input = DestinationInput(required=True)

    destination = graphene.Field(DestinationType)
    errors = graphene.List(FieldErrorType)

    def mutate(self, info, input):
        require_user(info)
        data = clean_input(input)
        data["trip"] = data.pop("trip_id", None)
        destination, errors = save_with_serializer(DestinationSerializer, info, data)
        return CreateDestination(destination=destination, errors=errors)


class UpdateDestination(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        input = DestinationInput(required=True)

    destination = graphene.Field(DestinationType)
    errors = graphene.List(FieldErrorType)

    def mutate(self, info, id, input):
        destination = get_or_error(visible_destinations(info), id, "Destination")
        if not can_write(info.context.user, destination.trip):
            raise GraphQLError("Vous n'avez pas le droit de modifier ce voyage.")
        data = clean_input(input)
        if "trip_id" in data:
            data["trip"] = data.pop("trip_id")
        destination, errors = save_with_serializer(
            DestinationSerializer, info, data, instance=destination, partial=True
        )
        return UpdateDestination(destination=destination, errors=errors)


class DeleteDestination(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    def mutate(self, info, id):
        destination = get_or_error(visible_destinations(info), id, "Destination")
        if not can_write(info.context.user, destination.trip):
            raise GraphQLError("Vous n'avez pas le droit de modifier ce voyage.")
        destination.delete()
        return DeleteDestination(ok=True)


class CreateActivity(graphene.Mutation):
    class Arguments:
        input = ActivityMutationInput(required=True)

    activity = graphene.Field(ActivityType)
    errors = graphene.List(FieldErrorType)

    def mutate(self, info, input):
        require_user(info)
        data = clean_input(input)
        data["destination"] = data.pop("destination_id", None)
        activity, errors = save_with_serializer(ActivitySerializer, info, data)
        return CreateActivity(activity=activity, errors=errors)


class UpdateActivity(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        input = ActivityMutationInput(required=True)

    activity = graphene.Field(ActivityType)
    errors = graphene.List(FieldErrorType)

    def mutate(self, info, id, input):
        activity = get_or_error(visible_activities(info), id, "Activité")
        if not can_write(info.context.user, activity.destination.trip):
            raise GraphQLError("Vous n'avez pas le droit de modifier ce voyage.")
        data = clean_input(input)
        if "destination_id" in data:
            data["destination"] = data.pop("destination_id")
        activity, errors = save_with_serializer(ActivitySerializer, info, data, instance=activity, partial=True)
        return UpdateActivity(activity=activity, errors=errors)


class DeleteActivity(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    def mutate(self, info, id):
        activity = get_or_error(visible_activities(info), id, "Activité")
        if not can_write(info.context.user, activity.destination.trip):
            raise GraphQLError("Vous n'avez pas le droit de modifier ce voyage.")
        activity.delete()
        return DeleteActivity(ok=True)


class AddParticipant(graphene.Mutation):
    class Arguments:
        trip_id = graphene.ID(required=True)
        username = graphene.String(required=True)
        role = graphene.String(default_value=Participation.Role.VIEWER)

    participation = graphene.Field(ParticipationType)
    errors = graphene.List(FieldErrorType)

    def mutate(self, info, trip_id, username, role):
        require_user(info)
        data = {"trip": trip_id, "username": username, "role": role}
        participation, errors = save_with_serializer(ParticipationSerializer, info, data)
        return AddParticipant(participation=participation, errors=errors)


class UpdateParticipantRole(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        role = graphene.String(required=True)

    participation = graphene.Field(ParticipationType)
    errors = graphene.List(FieldErrorType)

    def mutate(self, info, id, role):
        participation = get_or_error(visible_participations(info), id, "Participation")
        if not is_owner(info.context.user, participation.trip):
            raise GraphQLError("Seul le propriétaire du voyage peut gérer les participants.")
        participation, errors = save_with_serializer(
            ParticipationSerializer, info, {"role": role}, instance=participation, partial=True
        )
        return UpdateParticipantRole(participation=participation, errors=errors)


class RemoveParticipant(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    def mutate(self, info, id):
        participation = get_or_error(visible_participations(info), id, "Participation")
        user = info.context.user
        if participation.role == Participation.Role.OWNER:
            raise GraphQLError("Le propriétaire ne peut pas être retiré de son voyage.")
        if participation.user_id != user.id and not is_owner(user, participation.trip):
            raise GraphQLError("Seul le propriétaire du voyage peut gérer les participants.")
        participation.delete()
        return RemoveParticipant(ok=True)


class Mutation(graphene.ObjectType):
    token_auth = TokenAuth.Field()
    refresh_token = RefreshAccessToken.Field()
    register = Register.Field()
    create_trip = CreateTrip.Field()
    update_trip = UpdateTrip.Field()
    delete_trip = DeleteTrip.Field()
    duplicate_trip = DuplicateTrip.Field()
    create_destination = CreateDestination.Field()
    update_destination = UpdateDestination.Field()
    delete_destination = DeleteDestination.Field()
    create_activity = CreateActivity.Field()
    update_activity = UpdateActivity.Field()
    delete_activity = DeleteActivity.Field()
    add_participant = AddParticipant.Field()
    update_participant_role = UpdateParticipantRole.Field()
    remove_participant = RemoveParticipant.Field()
