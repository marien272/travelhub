from datetime import date
from unittest import mock

from django.db import IntegrityError
from django.test import TransactionTestCase

from accounts.models import User
from trips import services
from trips.models import Activity, Destination, Participation, Trip


class TransactionRollbackTests(TransactionTestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="ana", email="ana@test.ca", password="x")

    def itinerary(self):
        return [
            {
                "city": "Lima", "country": "Pérou",
                "arrival_date": date(2027, 8, 1), "departure_date": date(2027, 8, 5),
                "activities": [{"name": "Musée Larco", "date": date(2027, 8, 2)}],
            }
        ]

    def test_create_trip_rolls_back_when_a_step_fails(self):
        with mock.patch.object(Activity.objects, "bulk_create", side_effect=IntegrityError("échec simulé")):
            with self.assertRaises(IntegrityError):
                services.create_trip(
                    owner=self.user, title="Pérou",
                    start_date=date(2027, 8, 1), end_date=date(2027, 8, 10),
                    itinerary=self.itinerary(),
                )
        self.assertFalse(Trip.objects.exists())
        self.assertFalse(Destination.objects.exists())
        self.assertFalse(Participation.objects.exists())

    def test_duplicate_trip_rolls_back_when_a_step_fails(self):
        trip = services.create_trip(
            owner=self.user, title="Pérou",
            start_date=date(2027, 8, 1), end_date=date(2027, 8, 10),
            itinerary=self.itinerary(),
        )
        with mock.patch.object(Activity.objects, "bulk_create", side_effect=IntegrityError("échec simulé")):
            with self.assertRaises(IntegrityError):
                services.duplicate_trip(trip, self.user)
        self.assertEqual(Trip.objects.count(), 1)
        self.assertEqual(Destination.objects.count(), 1)
