from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import RedirectView
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

from graphql_api.views import JWTGraphQLView

schema_view = get_schema_view(
    openapi.Info(
        title="TravelHub API",
        default_version="v1",
        description=(
            "API REST de TravelHub : planification et gestion de voyages.\n\n"
            "1. Créez un compte via `POST /api/auth/register/`.\n"
            "2. Obtenez un jeton via `POST /api/auth/token/`.\n"
            "3. Cliquez sur **Authorize** et saisissez `Bearer <access>`."
        ),
        contact=openapi.Contact(email="yacine_yaddaden@uqar.ca"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path("", RedirectView.as_view(url="/swagger/", permanent=False)),
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/integrations/", include("integrations.urls")),
    path("api/", include("trips.urls")),
    path("graphql/", csrf_exempt(JWTGraphQLView.as_view(graphiql=settings.GRAPHIQL_ENABLED))),
    path("swagger/", schema_view.with_ui("swagger", cache_timeout=0), name="swagger-ui"),
    path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="redoc"),
    path("swagger.json", schema_view.without_ui(cache_timeout=0), name="openapi-schema"),
]
