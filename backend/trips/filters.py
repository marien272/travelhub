import django_filters
from django.db.models import Exists, OuterRef

from .models import Activity, Destination, Trip


class TripFilter(django_filters.FilterSet):
    status = django_filters.MultipleChoiceFilter(choices=Trip.Status.choices)
    start_after = django_filters.DateFilter(field_name="start_date", lookup_expr="gte")
    start_before = django_filters.DateFilter(field_name="start_date", lookup_expr="lte")
    end_after = django_filters.DateFilter(field_name="end_date", lookup_expr="gte")
    end_before = django_filters.DateFilter(field_name="end_date", lookup_expr="lte")
    min_budget = django_filters.NumberFilter(field_name="budget", lookup_expr="gte")
    max_budget = django_filters.NumberFilter(field_name="budget", lookup_expr="lte")
    country = django_filters.CharFilter(method="filter_country", label="Pays d'une des destinations")
    owned = django_filters.BooleanFilter(method="filter_owned", label="Seulement mes voyages (propriétaire)")

    class Meta:
        model = Trip
        fields = ["status"]

    def filter_country(self, queryset, name, value):
        matching = Destination.objects.filter(trip=OuterRef("pk"), country__icontains=value)
        return queryset.filter(Exists(matching))

    def filter_owned(self, queryset, name, value):
        user = self.request.user
        return queryset.filter(owner=user) if value else queryset.exclude(owner=user)


class DestinationFilter(django_filters.FilterSet):
    city = django_filters.CharFilter(lookup_expr="icontains")
    country = django_filters.CharFilter(lookup_expr="icontains")
    arrival_after = django_filters.DateFilter(field_name="arrival_date", lookup_expr="gte")
    arrival_before = django_filters.DateFilter(field_name="arrival_date", lookup_expr="lte")

    class Meta:
        model = Destination
        fields = ["trip", "country_code"]


class ActivityFilter(django_filters.FilterSet):
    trip = django_filters.NumberFilter(field_name="destination__trip")
    category = django_filters.MultipleChoiceFilter(choices=Activity.Category.choices)
    date_after = django_filters.DateFilter(field_name="date", lookup_expr="gte")
    date_before = django_filters.DateFilter(field_name="date", lookup_expr="lte")
    min_cost = django_filters.NumberFilter(field_name="cost", lookup_expr="gte")
    max_cost = django_filters.NumberFilter(field_name="cost", lookup_expr="lte")

    class Meta:
        model = Activity
        fields = ["destination"]
