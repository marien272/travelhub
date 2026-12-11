from datetime import date, timedelta
from unittest import mock

import requests
from django.core.cache import cache
from django.test import SimpleTestCase
from rest_framework import status

from trips.tests.base import TravelHubTestCase

from . import countries, open_meteo
from .exceptions import ExternalAPIError, ExternalServiceUnavailable, LocationNotFound

GEOCODING_PARIS = {
    "results": [
        {"name": "Paris", "latitude": 33.66, "longitude": -95.55, "country": "États-Unis", "country_code": "US"},
        {
            "name": "Paris", "latitude": 48.85341, "longitude": 2.3488, "country": "France", "country_code": "FR",
            "admin1": "Île-de-France", "timezone": "Europe/Paris", "population": 2138551, "elevation": 42,
        },
    ]
}

FORECAST = {
    "timezone": "Europe/Paris",
    "current": {
        "time": "2026-10-22T12:00", "temperature_2m": 14.2, "apparent_temperature": 12.9,
        "relative_humidity_2m": 70, "precipitation": 0.0, "weather_code": 3, "wind_speed_10m": 11.5,
    },
    "daily": {
        "time": ["2026-10-22", "2026-10-23"],
        "weather_code": [3, 61],
        "temperature_2m_max": [16.0, 13.1],
        "temperature_2m_min": [9.0, 8.2],
        "precipitation_sum": [0.0, 4.2],
        "precipitation_probability_max": [10, 80],
        "wind_speed_10m_max": [15.0, 22.3],
    },
}

COUNTRY_FR = {
    "data": {
        "country": {
            "code": "FR", "name": "France", "native": "France", "capital": "Paris", "emoji": "🇫🇷",
            "currency": "EUR", "currencies": ["EUR"], "phone": "33",
            "continent": {"code": "EU", "name": "Europe"},
            "languages": [{"code": "fr", "name": "French", "native": "Français"}],
        }
    }
}


def fake_response(payload, code=200):
    response = mock.Mock(status_code=code)
    response.json.return_value = payload
    return response


def route(geocoding=None, forecast=None, country=None):
    def handler(method, url, **kwargs):
        if "geocoding" in url:
            return geocoding() if callable(geocoding) else fake_response(geocoding)
        if "forecast" in url:
            return forecast() if callable(forecast) else fake_response(forecast)
        return country() if callable(country) else fake_response(country)

    return handler


class OpenMeteoTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    @mock.patch("integrations.http.requests.request")
    def test_geocode_picks_matching_country(self, request):
        request.return_value = fake_response(GEOCODING_PARIS)
        location = open_meteo.geocode("Paris", "France")
        self.assertEqual(location["country_code"], "FR")
        self.assertEqual(location["timezone"], "Europe/Paris")
        self.assertEqual(request.call_args.kwargs["params"]["name"], "Paris")

    @mock.patch("integrations.http.requests.request")
    def test_geocode_accepts_iso_code_and_uses_cache(self, request):
        request.return_value = fake_response(GEOCODING_PARIS)
        open_meteo.geocode("Paris", "fr")
        open_meteo.geocode("Paris", "fr")
        self.assertEqual(request.call_count, 1)

    @mock.patch("integrations.http.requests.request")
    def test_geocode_unknown_city(self, request):
        request.return_value = fake_response({"generationtime_ms": 0.5})
        with self.assertRaises(LocationNotFound):
            open_meteo.geocode("Zzyzxville", "")

    @mock.patch("integrations.http.requests.request")
    def test_geocode_wrong_country(self, request):
        request.return_value = fake_response(GEOCODING_PARIS)
        with self.assertRaises(LocationNotFound):
            open_meteo.geocode("Paris", "Japon")

    @mock.patch("integrations.http.requests.request", side_effect=requests.Timeout)
    def test_timeout_is_reported_as_unavailable(self, request):
        with self.assertRaises(ExternalServiceUnavailable):
            open_meteo.geocode("Paris")

    @mock.patch("integrations.http.requests.request")
    def test_server_error_is_reported_as_unavailable(self, request):
        request.return_value = fake_response({}, code=502)
        with self.assertRaises(ExternalServiceUnavailable):
            open_meteo.geocode("Paris")

    @mock.patch("integrations.http.requests.request")
    def test_weather_is_transformed(self, request):
        request.return_value = fake_response(FORECAST)
        weather = open_meteo.get_weather(48.85, 2.35)
        self.assertEqual(weather["current"]["conditions"], "Couvert")
        self.assertEqual(weather["daily"][1]["conditions"], "Pluie faible")
        self.assertEqual(weather["daily"][1]["precipitation_probability"], 80)
        self.assertNotIn("temperature_2m", weather["current"])

    def test_forecast_window(self):
        today = date(2026, 10, 22)
        self.assertEqual(
            open_meteo.forecast_window(date(2026, 10, 25), date(2026, 11, 20), today),
            (date(2026, 10, 25), date(2026, 11, 6), "sejour"),
        )
        first, last, period = open_meteo.forecast_window(date(2027, 4, 1), date(2027, 4, 7), today)
        self.assertEqual((first, last - first, period), (today, timedelta(days=6), "prochains_jours"))


class CountriesTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    @mock.patch("integrations.http.requests.request")
    def test_country_query_uses_variables(self, request):
        request.return_value = fake_response(COUNTRY_FR)
        country = countries.get_country("fr")
        self.assertEqual(country["capital"], "Paris")
        self.assertEqual(country["continent"]["name"], "Europe")
        body = request.call_args.kwargs["json"]
        self.assertEqual(body["variables"], {"code": "FR"})
        self.assertIn("country(code: $code)", body["query"])

    @mock.patch("integrations.http.requests.request")
    def test_unknown_country(self, request):
        request.return_value = fake_response({"data": {"country": None}})
        with self.assertRaises(LocationNotFound):
            countries.get_country("ZZ")

    def test_invalid_code_does_not_call_service(self):
        with mock.patch("integrations.http.requests.request") as request:
            with self.assertRaises(LocationNotFound):
                countries.get_country("France")
            request.assert_not_called()

    @mock.patch("integrations.http.requests.request")
    def test_graphql_errors(self, request):
        request.return_value = fake_response({"errors": [{"message": "Syntax Error"}]})
        with self.assertRaises(ExternalAPIError):
            countries.get_country("FR")


class AggregationApiTests(TravelHubTestCase):
    def setUp(self):
        super().setUp()
        self.destination.city = "Paris"
        self.destination.country = "France"
        self.destination.save()
        self.login(self.viewer)
        self.url = f"/api/destinations/{self.destination.id}/details/"

    @mock.patch("integrations.http.requests.request")
    def test_details_combine_all_sources(self, request):
        request.side_effect = route(GEOCODING_PARIS, FORECAST, COUNTRY_FR)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["errors"], {})
        self.assertEqual(response.data["summary"]["capital"], "Paris")
        self.assertEqual(response.data["summary"]["current_conditions"], "Couvert")
        self.assertEqual(response.data["destination"]["activities"][0]["name"], "Temple Senso-ji")
        self.destination.refresh_from_db()
        self.assertEqual(self.destination.country_code, "FR")
        self.assertIsNotNone(self.destination.latitude)

    @mock.patch("integrations.http.requests.request")
    def test_details_survive_partial_failure(self, request):
        def unavailable():
            raise requests.ConnectionError

        request.side_effect = route(GEOCODING_PARIS, unavailable, COUNTRY_FR)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("weather", response.data["errors"])
        self.assertEqual(response.data["sources"]["countries_graphql"], "ok")
        self.assertEqual(response.data["country"]["currency"], "EUR")

    @mock.patch("integrations.http.requests.request")
    def test_unknown_destination_is_reported(self, request):
        request.side_effect = route({"results": []}, FORECAST, {"data": {"countries": []}})
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("geolocation", response.data["errors"])
        self.assertIsNone(response.data["weather"])

    def test_stranger_cannot_read_details(self):
        self.login(self.stranger)
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_404_NOT_FOUND)

    @mock.patch("integrations.http.requests.request", side_effect=requests.Timeout)
    def test_proxy_endpoints_return_proper_status(self, request):
        self.assertEqual(
            self.client.get("/api/integrations/geocode/?city=Paris").status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )
        self.assertEqual(
            self.client.get("/api/integrations/weather/?latitude=200&longitude=0").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.get("/api/integrations/countries/XYZ/").status_code, status.HTTP_404_NOT_FOUND
        )
