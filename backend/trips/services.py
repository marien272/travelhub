from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Count, DecimalField, Q, Sum, Value
from django.db.models.functions import Coalesce

from .models import Activity, Destination, Participation, Trip


def trips_visible_to(user):
    if not user or not user.is_authenticated:
        return Trip.objects.none()
    member_trips = Participation.objects.filter(user=user).values("trip_id")
    return Trip.objects.filter(Q(owner=user) | Q(pk__in=member_trips))


def money_sum(field):
    return Coalesce(Sum(field), Value(Decimal("0")), output_field=DecimalField(max_digits=12, decimal_places=2))


def with_trip_totals(queryset):
    return queryset.annotate(
        destinations_count=Count("destinations", distinct=True),
        activities_count=Count("destinations__activities", distinct=True),
        total_cost=money_sum("destinations__activities__cost"),
    )


def with_destination_totals(queryset):
    return queryset.annotate(activities_count=Count("activities"), total_cost=money_sum("activities__cost"))


@transaction.atomic
def create_trip(owner, itinerary=None, **trip_data):
    trip = Trip.objects.create(owner=owner, **trip_data)
    Participation.objects.create(trip=trip, user=owner, role=Participation.Role.OWNER)
    for destination_data in itinerary or []:
        activities = destination_data.pop("activities", [])
        destination = Destination.objects.create(trip=trip, **destination_data)
        Activity.objects.bulk_create(Activity(destination=destination, **a) for a in activities)
    return trip


@transaction.atomic
def duplicate_trip(trip, new_owner, new_start_date=None, title=None):
    shift = timedelta(0)
    if new_start_date:
        shift = new_start_date - trip.start_date

    copy = Trip.objects.create(
        owner=new_owner,
        title=title or f"{trip.title} (copie)",
        description=trip.description,
        cover_image_url=trip.cover_image_url,
        start_date=trip.start_date + shift,
        end_date=trip.end_date + shift,
        status=Trip.Status.DRAFT,
        budget=trip.budget,
    )
    Participation.objects.create(trip=copy, user=new_owner, role=Participation.Role.OWNER)

    for destination in trip.destinations.prefetch_related("activities"):
        new_destination = Destination.objects.create(
            trip=copy,
            city=destination.city,
            country=destination.country,
            country_code=destination.country_code,
            arrival_date=destination.arrival_date + shift,
            departure_date=destination.departure_date + shift,
            latitude=destination.latitude,
            longitude=destination.longitude,
            notes=destination.notes,
            image_url=destination.image_url,
        )
        Activity.objects.bulk_create(
            Activity(
                destination=new_destination,
                name=activity.name,
                description=activity.description,
                category=activity.category,
                date=activity.date + shift,
                start_time=activity.start_time,
                cost=activity.cost,
            )
            for activity in destination.activities.all()
        )
    return copy


@transaction.atomic
def transfer_ownership(trip, new_owner):
    old_owner = trip.owner
    participation = trip.participations.select_for_update().get(user=new_owner)
    participation.role = Participation.Role.OWNER
    participation.save(update_fields=["role"])
    trip.participations.filter(user=old_owner).update(role=Participation.Role.EDITOR)
    trip.owner = new_owner
    trip.save(update_fields=["owner", "updated_at"])
    return trip
