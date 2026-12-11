from graphql import GraphQLError
from rest_framework.exceptions import PermissionDenied

from trips import services
from trips.models import Activity, Destination, Participation

from .types import FieldErrorType


def require_user(info):
    user = info.context.user
    if not user or not user.is_authenticated:
        raise GraphQLError("Authentification requise : envoyez l'en-tête « Authorization: Bearer <jeton> ».")
    return user


def visible_trips(info):
    return services.trips_visible_to(require_user(info))


def visible_destinations(info):
    return Destination.objects.filter(trip__in=visible_trips(info)).select_related("trip")


def visible_activities(info):
    return Activity.objects.filter(destination__trip__in=visible_trips(info)).select_related("destination__trip")


def visible_participations(info):
    return Participation.objects.filter(trip__in=visible_trips(info)).select_related("trip", "user")


def get_or_error(queryset, pk, label):
    obj = queryset.filter(pk=pk).first()
    if obj is None:
        raise GraphQLError(f"{label} introuvable.")
    return obj


def flatten_errors(errors, prefix=""):
    result = []
    if isinstance(errors, dict):
        for key, value in errors.items():
            name = f"{prefix}.{key}" if prefix else str(key)
            result.extend(flatten_errors(value, name))
    elif isinstance(errors, list) and errors and all(isinstance(e, str) for e in errors):
        result.append(FieldErrorType(field=prefix or "non_field_errors", messages=[str(e) for e in errors]))
    elif isinstance(errors, list):
        for index, value in enumerate(errors):
            result.extend(flatten_errors(value, f"{prefix}[{index}]"))
    else:
        result.append(FieldErrorType(field=prefix or "non_field_errors", messages=[str(errors)]))
    return result


def save_with_serializer(serializer_class, info, data, instance=None, partial=False):
    serializer = serializer_class(instance, data=data, partial=partial, context={"request": info.context})
    try:
        if not serializer.is_valid():
            return None, flatten_errors(serializer.errors)
    except PermissionDenied as error:
        raise GraphQLError(str(error.detail))
    return serializer.save(), []


def clean_input(data):
    return {key: value for key, value in dict(data).items() if value is not None}
