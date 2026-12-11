import unicodedata
from datetime import date, timedelta

from django.conf import settings
from django.core.cache import cache

from .exceptions import ExternalAPIError, LocationNotFound, NoDataAvailable
from .http import call_external

SERVICE = "Open-Meteo"
FORECAST_HORIZON_DAYS = 16

WEATHER_CODES = {
    0: "Ciel dégagé",
    1: "Plutôt dégagé",
    2: "Partiellement nuageux",
    3: "Couvert",
    45: "Brouillard",
    48: "Brouillard givrant",
    51: "Bruine légère",
    53: "Bruine modérée",
    55: "Bruine dense",
    56: "Bruine verglaçante légère",
    57: "Bruine verglaçante dense",
    61: "Pluie faible",
    63: "Pluie modérée",
    65: "Pluie forte",
    66: "Pluie verglaçante légère",
    67: "Pluie verglaçante forte",
    71: "Neige faible",
    73: "Neige modérée",
    75: "Neige forte",
    77: "Grains de neige",
    80: "Averses de pluie faibles",
    81: "Averses de pluie modérées",
    82: "Averses de pluie violentes",
    85: "Averses de neige faibles",
    86: "Averses de neige fortes",
    95: "Orage",
    96: "Orage avec grêle faible",
    99: "Orage avec grêle forte",
}


def describe(code):
    return WEATHER_CODES.get(code, "Conditions inconnues")


def normalize(text):
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()
    return " ".join(text.lower().replace("-", " ").split())


def country_matches(result, country):
    if not country:
        return True
    wanted = normalize(country)
    if len(wanted) == 2 and wanted == normalize(result.get("country_code")):
        return True
    found = normalize(result.get("country"))
    return bool(found) and (wanted == found or wanted in found or found in wanted)


def geocode(city, country=""):
    city = (city or "").strip()
    if not city:
        raise LocationNotFound("Le nom de la ville est obligatoire pour la géolocalisation.")

    cache_key = f"geocode:{normalize(city)}:{normalize(country)}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    data = call_external(
        "GET",
        settings.OPEN_METEO_GEOCODING_URL,
        SERVICE,
        params={"name": city, "count": 10, "language": "fr", "format": "json"},
    )
    results = data.get("results") or []
    match = next((r for r in results if country_matches(r, country)), None)
    if match is None:
        where = f"{city}, {country}" if country else city
        raise LocationNotFound(f"Aucune localité correspondant à « {where} » n'a été trouvée.")

    try:
        location = {
            "name": match["name"],
            "latitude": match["latitude"],
            "longitude": match["longitude"],
            "country": match.get("country", ""),
            "country_code": (match.get("country_code") or "").upper(),
            "region": match.get("admin1", ""),
            "timezone": match.get("timezone", ""),
            "population": match.get("population"),
            "elevation": match.get("elevation"),
        }
    except KeyError:
        raise ExternalAPIError("Réponse de géocodage incomplète.")

    cache.set(cache_key, location, settings.EXTERNAL_API_CACHE_SECONDS)
    return location


def forecast_window(start=None, end=None, today=None):
    today = today or date.today()
    horizon = today + timedelta(days=FORECAST_HORIZON_DAYS - 1)
    if start and end and end >= today and start <= horizon:
        return max(start, today), min(end, horizon), "sejour"
    return today, today + timedelta(days=6), "prochains_jours"


def get_weather(latitude, longitude, start=None, end=None):
    first_day, last_day, period = forecast_window(start, end)
    cache_key = f"weather:{round(float(latitude), 3)}:{round(float(longitude), 3)}:{first_day}:{last_day}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    data = call_external(
        "GET",
        settings.OPEN_METEO_FORECAST_URL,
        SERVICE,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
            "precipitation,weather_code,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,"
            "precipitation_probability_max,wind_speed_10m_max",
            "timezone": "auto",
            "start_date": first_day.isoformat(),
            "end_date": last_day.isoformat(),
        },
    )

    current = data.get("current")
    daily = data.get("daily") or {}
    if not current and not daily.get("time"):
        raise NoDataAvailable("Aucune donnée météorologique n'est disponible pour cet endroit.")

    weather = {
        "timezone": data.get("timezone", ""),
        "units": {"temperature": "°C", "precipitation": "mm", "wind": "km/h"},
        "current": None,
        "period": period,
        "note": None,
        "daily": [],
    }
    if period == "prochains_jours" and start:
        weather["note"] = (
            "Les dates du séjour sont hors de la fenêtre de prévision "
            f"({FORECAST_HORIZON_DAYS} jours) : prévisions des 7 prochains jours."
        )
    if current:
        weather["current"] = {
            "time": current.get("time"),
            "temperature": current.get("temperature_2m"),
            "feels_like": current.get("apparent_temperature"),
            "humidity": current.get("relative_humidity_2m"),
            "precipitation": current.get("precipitation"),
            "wind_speed": current.get("wind_speed_10m"),
            "weather_code": current.get("weather_code"),
            "conditions": describe(current.get("weather_code")),
        }
    for index, day in enumerate(daily.get("time", [])):
        def value(key):
            values = daily.get(key) or []
            return values[index] if index < len(values) else None

        weather["daily"].append(
            {
                "date": day,
                "conditions": describe(value("weather_code")),
                "weather_code": value("weather_code"),
                "temperature_max": value("temperature_2m_max"),
                "temperature_min": value("temperature_2m_min"),
                "precipitation": value("precipitation_sum"),
                "precipitation_probability": value("precipitation_probability_max"),
                "wind_speed_max": value("wind_speed_10m_max"),
            }
        )

    cache.set(cache_key, weather, 600)
    return weather
