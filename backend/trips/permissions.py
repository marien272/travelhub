from rest_framework.permissions import SAFE_METHODS, BasePermission

from .models import Activity, Destination, Participation, Trip

WRITE_ROLES = {Participation.Role.OWNER, Participation.Role.EDITOR}


def trip_of(obj):
    if isinstance(obj, Trip):
        return obj
    if isinstance(obj, (Destination, Participation)):
        return obj.trip
    if isinstance(obj, Activity):
        return obj.destination.trip
    return None


def can_read(user, trip):
    return trip.role_of(user) is not None


def can_write(user, trip):
    return trip.role_of(user) in WRITE_ROLES


def is_owner(user, trip):
    return trip.role_of(user) == Participation.Role.OWNER


class TripRolePermission(BasePermission):
    message = "Vous n'avez pas les droits nécessaires sur ce voyage."

    def has_object_permission(self, request, view, obj):
        trip = trip_of(obj)
        role = trip.role_of(request.user)
        if role is None:
            return False
        if request.method in SAFE_METHODS:
            return True
        if isinstance(obj, Trip) and request.method == "DELETE":
            return role == Participation.Role.OWNER
        return role in WRITE_ROLES


class ParticipationPermission(BasePermission):
    message = "Seul le propriétaire du voyage peut gérer les participants."

    def has_object_permission(self, request, view, obj):
        role = obj.trip.role_of(request.user)
        if role is None:
            return False
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE" and obj.user_id == request.user.id:
            return obj.role != Participation.Role.OWNER
        return role == Participation.Role.OWNER
