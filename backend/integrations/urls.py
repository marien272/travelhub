from django.urls import path

from .views import CountryView, GeocodeView, WeatherView

urlpatterns = [
    path("geocode/", GeocodeView.as_view(), name="geocode"),
    path("weather/", WeatherView.as_view(), name="weather"),
    path("countries/<str:code>/", CountryView.as_view(), name="country"),
]
