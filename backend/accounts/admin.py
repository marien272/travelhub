from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from trips.models import Participation

from .models import User


class ParticipationInline(admin.TabularInline):
    model = Participation
    fk_name = "user"
    extra = 0
    autocomplete_fields = ["trip"]


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ["username", "email", "first_name", "last_name", "is_staff", "is_active", "date_joined"]
    list_filter = ["is_staff", "is_active", "is_superuser"]
    search_fields = ["username", "email", "first_name", "last_name"]
    fieldsets = BaseUserAdmin.fieldsets + (("Profil TravelHub", {"fields": ("bio",)}),)
    add_fieldsets = BaseUserAdmin.add_fieldsets + ((None, {"fields": ("email",)}),)
    inlines = [ParticipationInline]
