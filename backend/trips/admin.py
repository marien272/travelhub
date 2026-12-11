from django.contrib import admin
from django.db.models import Count, Sum

from .models import Activity, Destination, Participation, Trip


class ParticipationInline(admin.TabularInline):
    model = Participation
    extra = 0
    autocomplete_fields = ["user"]


class DestinationInline(admin.TabularInline):
    model = Destination
    extra = 0
    fields = ["city", "country", "arrival_date", "departure_date"]
    show_change_link = True


class ActivityInline(admin.TabularInline):
    model = Activity
    extra = 0
    fields = ["name", "category", "date", "start_time", "cost"]


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "start_date", "end_date", "status", "budget", "nb_destinations", "total_cost"]
    list_filter = ["status", "start_date"]
    search_fields = ["title", "description", "owner__username"]
    date_hierarchy = "start_date"
    list_editable = ["status"]
    autocomplete_fields = ["owner"]
    readonly_fields = ["created_at", "updated_at"]
    inlines = [ParticipationInline, DestinationInline]
    fieldsets = [
        (None, {"fields": ["title", "description", "owner", "status"]}),
        ("Planification", {"fields": ["start_date", "end_date", "budget"]}),
        ("Suivi", {"fields": ["created_at", "updated_at"], "classes": ["collapse"]}),
    ]

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("owner")
            .annotate(
                destinations_total=Count("destinations", distinct=True),
                cost_total=Sum("destinations__activities__cost"),
            )
        )

    @admin.display(description="Destinations", ordering="destinations_total")
    def nb_destinations(self, obj):
        return obj.destinations_total

    @admin.display(description="Coût des activités", ordering="cost_total")
    def total_cost(self, obj):
        return obj.cost_total or 0


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ["city", "country", "country_code", "trip", "arrival_date", "departure_date", "has_coordinates"]
    list_filter = ["country", "arrival_date"]
    search_fields = ["city", "country", "trip__title"]
    autocomplete_fields = ["trip"]
    list_select_related = ["trip"]
    inlines = [ActivityInline]

    @admin.display(description="Géolocalisée", boolean=True)
    def has_coordinates(self, obj):
        return obj.latitude is not None


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "date", "start_time", "cost", "destination"]
    list_filter = ["category", "date"]
    search_fields = ["name", "description", "destination__city", "destination__trip__title"]
    autocomplete_fields = ["destination"]
    list_select_related = ["destination"]
    date_hierarchy = "date"


@admin.register(Participation)
class ParticipationAdmin(admin.ModelAdmin):
    list_display = ["user", "trip", "role", "joined_at"]
    list_filter = ["role", "joined_at"]
    search_fields = ["user__username", "trip__title"]
    autocomplete_fields = ["user", "trip"]
    list_select_related = ["user", "trip"]


admin.site.site_header = "TravelHub — Administration"
admin.site.site_title = "TravelHub"
admin.site.index_title = "Gestion des données"
