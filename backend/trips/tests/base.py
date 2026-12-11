from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework.test import APITestCase

from trips import services
from trips.models import Activity, Destination, Participation

User = get_user_model()
PASSWORD = "Voyage-Secret-2026"


class TravelHubTestCase(APITestCase):
    def setUp(self):
        cache.clear()
        self.owner = self.make_user("owner")
        self.editor = self.make_user("editor")
        self.viewer = self.make_user("viewer")
        self.stranger = self.make_user("stranger")

        self.trip = services.create_trip(
            owner=self.owner,
            title="Voyage au Japon",
            description="Tokyo et Kyoto",
            start_date=date(2027, 4, 1),
            end_date=date(2027, 4, 14),
            budget=Decimal("4000"),
        )
        Participation.objects.create(trip=self.trip, user=self.editor, role=Participation.Role.EDITOR)
        Participation.objects.create(trip=self.trip, user=self.viewer, role=Participation.Role.VIEWER)

        self.destination = Destination.objects.create(
            trip=self.trip,
            city="Tokyo",
            country="Japon",
            arrival_date=date(2027, 4, 1),
            departure_date=date(2027, 4, 7),
        )
        self.activity = Activity.objects.create(
            destination=self.destination,
            name="Temple Senso-ji",
            category=Activity.Category.CULTURE,
            date=date(2027, 4, 2),
            cost=Decimal("0"),
        )

    def make_user(self, username):
        return User.objects.create_user(username=username, email=f"{username}@test.ca", password=PASSWORD)

    def login(self, user):
        self.client.force_authenticate(user=user)
