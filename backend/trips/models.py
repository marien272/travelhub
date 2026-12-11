from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q

from . import validators


class Trip(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Brouillon"
        PLANNED = "planned", "Planifié"
        ONGOING = "ongoing", "En cours"
        COMPLETED = "completed", "Terminé"
        CANCELLED = "cancelled", "Annulé"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_trips",
        verbose_name="propriétaire",
    )
    title = models.CharField("titre", max_length=150)
    description = models.TextField(blank=True)
    start_date = models.DateField("date de début")
    end_date = models.DateField("date de fin")
    status = models.CharField("statut", max_length=20, choices=Status.choices, default=Status.DRAFT)
    cover_image_url = models.URLField("image de couverture", max_length=500, blank=True)
    budget = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0"))],
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Participation",
        related_name="trips",
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "voyage"
        ordering = ["-start_date", "title"]
        constraints = [
            models.CheckConstraint(condition=Q(end_date__gte=F("start_date")), name="trip_end_after_start"),
            models.CheckConstraint(condition=Q(budget__isnull=True) | Q(budget__gte=0), name="trip_budget_positive"),
        ]
        indexes = [models.Index(fields=["owner", "status"])]

    def __str__(self):
        return self.title

    def clean(self):
        errors = validators.check_date_range(self.start_date, self.end_date, "start_date", "end_date", "voyage")
        errors.update(validators.check_trip_contains_children(self, self.start_date, self.end_date))
        if errors:
            raise ValidationError(errors)

    def role_of(self, user):
        if not user or not user.is_authenticated:
            return None
        if self.owner_id == user.id:
            return Participation.Role.OWNER
        participation = self.participations.filter(user=user).first()
        return participation.role if participation else None


class Participation(models.Model):
    class Role(models.TextChoices):
        OWNER = "owner", "Propriétaire"
        EDITOR = "editor", "Éditeur"
        VIEWER = "viewer", "Lecteur"

    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="participations", verbose_name="voyage")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="participations",
        verbose_name="utilisateur",
    )
    role = models.CharField("rôle", max_length=10, choices=Role.choices, default=Role.VIEWER)
    joined_at = models.DateTimeField("ajouté le", auto_now_add=True)

    class Meta:
        verbose_name = "participation"
        ordering = ["trip", "joined_at"]
        constraints = [
            models.UniqueConstraint(fields=["trip", "user"], name="unique_participation"),
        ]

    def __str__(self):
        return f"{self.user} → {self.trip} ({self.get_role_display()})"


class Destination(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="destinations", verbose_name="voyage")
    city = models.CharField("ville", max_length=120)
    country = models.CharField("pays", max_length=120)
    country_code = models.CharField("code pays", max_length=2, blank=True)
    arrival_date = models.DateField("date d'arrivée")
    departure_date = models.DateField("date de départ")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    notes = models.TextField(blank=True)
    image_url = models.URLField("image", max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "destination"
        ordering = ["arrival_date", "city"]
        constraints = [
            models.CheckConstraint(
                condition=Q(departure_date__gte=F("arrival_date")),
                name="destination_departure_after_arrival",
            ),
        ]

    def __str__(self):
        return f"{self.city}, {self.country}"

    def clean(self):
        errors = validators.check_date_range(
            self.arrival_date, self.departure_date, "arrival_date", "departure_date", "destination"
        )
        trip = self.trip if self.trip_id else None
        errors.update(validators.check_destination_in_trip(trip, self.arrival_date, self.departure_date))
        errors.update(
            validators.check_destination_contains_activities(self, self.arrival_date, self.departure_date)
        )
        if errors:
            raise ValidationError(errors)


class Activity(models.Model):
    class Category(models.TextChoices):
        CULTURE = "culture", "Culture"
        NATURE = "nature", "Nature"
        GASTRONOMY = "gastronomy", "Gastronomie"
        SPORT = "sport", "Sport"
        SHOPPING = "shopping", "Magasinage"
        NIGHTLIFE = "nightlife", "Vie nocturne"
        TRANSPORT = "transport", "Transport"
        OTHER = "other", "Autre"

    destination = models.ForeignKey(
        Destination, on_delete=models.CASCADE, related_name="activities", verbose_name="destination"
    )
    name = models.CharField("nom", max_length=150)
    description = models.TextField(blank=True)
    category = models.CharField("catégorie", max_length=20, choices=Category.choices, default=Category.OTHER)
    date = models.DateField()
    start_time = models.TimeField("heure", null=True, blank=True)
    cost = models.DecimalField(
        "coût",
        max_digits=10,
        decimal_places=2,
        default=Decimal("0"),
        validators=[MinValueValidator(Decimal("0"))],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "activité"
        ordering = ["date", "start_time", "name"]
        constraints = [
            models.CheckConstraint(condition=Q(cost__gte=0), name="activity_cost_positive"),
        ]

    def __str__(self):
        return self.name

    @property
    def trip(self):
        return self.destination.trip

    def clean(self):
        destination = self.destination if self.destination_id else None
        errors = validators.check_activity_in_destination(destination, self.date)
        if errors:
            raise ValidationError(errors)
