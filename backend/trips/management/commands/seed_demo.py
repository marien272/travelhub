from datetime import date, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from trips import services
from trips.models import Participation, Trip

User = get_user_model()

DEMO_PASSWORD = "TravelHub2026!"


class Command(BaseCommand):
    help = "Crée des utilisateurs et des voyages de démonstration."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Supprime d'abord les données de démonstration.")

    def make_user(self, username, first_name, last_name):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={"email": f"{username}@travelhub.local", "first_name": first_name, "last_name": last_name},
        )
        if created:
            user.set_password(DEMO_PASSWORD)
            user.save()
        return user

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            User.objects.filter(username__in=["alice", "bob", "carla"]).delete()

        alice = self.make_user("alice", "Alice", "Tremblay")
        bob = self.make_user("bob", "Bob", "Gagnon")
        carla = self.make_user("carla", "Carla", "Roy")

        if Trip.objects.filter(owner=alice).exists():
            self.stdout.write(self.style.WARNING("Les données existent déjà (utilisez --reset pour recommencer)."))
            return

        start = date.today() + timedelta(days=5)
        europe = services.create_trip(
            owner=alice,
            title="Escapade européenne",
            description="Deux semaines entre la France et l'Italie.",
            start_date=start,
            end_date=start + timedelta(days=12),
            status=Trip.Status.PLANNED,
            budget=Decimal("3500.00"),
            itinerary=[
                {
                    "city": "Paris",
                    "country": "France",
                    "arrival_date": start,
                    "departure_date": start + timedelta(days=5),
                    "notes": "Hôtel près du Marais.",
                    "activities": [
                        {"name": "Musée du Louvre", "category": "culture", "date": start + timedelta(days=1),
                         "start_time": time(9, 30), "cost": Decimal("22.00")},
                        {"name": "Croisière sur la Seine", "category": "nature", "date": start + timedelta(days=2),
                         "start_time": time(19, 0), "cost": Decimal("35.00")},
                        {"name": "Souper au bistrot", "category": "gastronomy", "date": start + timedelta(days=3),
                         "cost": Decimal("85.00")},
                    ],
                },
                {
                    "city": "Rome",
                    "country": "Italie",
                    "arrival_date": start + timedelta(days=6),
                    "departure_date": start + timedelta(days=12),
                    "activities": [
                        {"name": "Colisée", "category": "culture", "date": start + timedelta(days=7),
                         "start_time": time(10, 0), "cost": Decimal("18.00")},
                        {"name": "Cours de pâtes fraîches", "category": "gastronomy",
                         "date": start + timedelta(days=9), "cost": Decimal("70.00")},
                    ],
                },
            ],
        )
        Participation.objects.create(trip=europe, user=bob, role=Participation.Role.EDITOR)
        Participation.objects.create(trip=europe, user=carla, role=Participation.Role.VIEWER)

        later = date.today() + timedelta(days=60)
        services.create_trip(
            owner=bob,
            title="Road trip en Gaspésie",
            description="Tour de la péninsule.",
            start_date=later,
            end_date=later + timedelta(days=6),
            status=Trip.Status.DRAFT,
            budget=Decimal("1200.00"),
            itinerary=[
                {
                    "city": "Rimouski",
                    "country": "Canada",
                    "arrival_date": later,
                    "departure_date": later + timedelta(days=1),
                    "activities": [
                        {"name": "Parc du Bic", "category": "nature", "date": later, "cost": Decimal("9.50")},
                    ],
                },
                {
                    "city": "Percé",
                    "country": "Canada",
                    "arrival_date": later + timedelta(days=2),
                    "departure_date": later + timedelta(days=6),
                    "activities": [
                        {"name": "Île Bonaventure", "category": "nature", "date": later + timedelta(days=3),
                         "cost": Decimal("45.00")},
                    ],
                },
            ],
        )

        past = date.today() - timedelta(days=200)
        services.create_trip(
            owner=alice,
            title="Week-end à Tokyo",
            start_date=past,
            end_date=past + timedelta(days=3),
            status=Trip.Status.COMPLETED,
            itinerary=[
                {"city": "Tokyo", "country": "Japon", "arrival_date": past, "departure_date": past + timedelta(days=3)},
            ],
        )

        self.stdout.write(self.style.SUCCESS(f"Utilisateurs alice, bob, carla créés (mot de passe : {DEMO_PASSWORD})."))
