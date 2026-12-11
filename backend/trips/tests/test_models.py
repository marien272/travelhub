from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from trips.models import Activity, Destination, Participation, Trip

from .base import TravelHubTestCase


class ModelConstraintTests(TravelHubTestCase):
    def test_database_rejects_trip_ending_before_start(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Trip.objects.create(owner=self.owner, title="X", start_date=date(2027, 5, 10), end_date=date(2027, 5, 1))

    def test_database_rejects_negative_activity_cost(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Activity.objects.create(destination=self.destination, name="X", date=date(2027, 4, 2), cost=Decimal("-5"))

    def test_participation_is_unique_per_trip(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Participation.objects.create(trip=self.trip, user=self.viewer)

    def test_clean_rejects_destination_outside_trip(self):
        destination = Destination(
            trip=self.trip, city="Osaka", country="Japon",
            arrival_date=date(2027, 3, 30), departure_date=date(2027, 4, 2),
        )
        with self.assertRaises(ValidationError) as context:
            destination.full_clean()
        self.assertIn("arrival_date", context.exception.message_dict)

    def test_clean_rejects_activity_outside_destination(self):
        activity = Activity(destination=self.destination, name="Kyoto", date=date(2027, 4, 10))
        with self.assertRaises(ValidationError):
            activity.full_clean()

    def test_role_of_and_reverse_relations(self):
        self.assertEqual(self.trip.role_of(self.owner), Participation.Role.OWNER)
        self.assertEqual(self.trip.role_of(self.viewer), Participation.Role.VIEWER)
        self.assertIsNone(self.trip.role_of(self.stranger))
        self.assertEqual(self.destination.activities.count(), 1)
        self.assertIn(self.trip, self.editor.trips.all())
        self.assertEqual(self.activity.trip, self.trip)

    def test_deleting_trip_cascades(self):
        self.trip.delete()
        self.assertFalse(Destination.objects.exists())
        self.assertFalse(Activity.objects.exists())
        self.assertFalse(Participation.objects.exists())
