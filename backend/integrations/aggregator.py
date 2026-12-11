from decimal import Decimal

from . import countries, open_meteo
from .exceptions import ExternalAPIError


def resolve_location(destination):
    if destination.latitude is not None and destination.longitude is not None and destination.country_code:
        return {
            "name": destination.city,
            "latitude": float(destination.latitude),
            "longitude": float(destination.longitude),
            "country": destination.country,
            "country_code": destination.country_code,
            "source": "base_de_donnees",
        }

    location = open_meteo.geocode(destination.city, destination.country)
    destination.latitude = Decimal(str(location["latitude"])).quantize(Decimal("0.000001"))
    destination.longitude = Decimal(str(location["longitude"])).quantize(Decimal("0.000001"))
    destination.country_code = location["country_code"]
    destination.save(update_fields=["latitude", "longitude", "country_code"])
    return {**location, "source": "open_meteo"}


def build_summary(destination, location, weather, country):
    summary = {
        "city": destination.city,
        "country": country["name"] if country else destination.country,
        "flag": country["emoji"] if country else None,
        "capital": country["capital"] if country else None,
        "continent": country["continent"].get("name") if country else None,
        "currency": country["currency"] if country else None,
        "languages": [lang["name"] for lang in country["languages"]] if country else [],
        "coordinates": None,
        "timezone": None,
        "current_temperature": None,
        "current_conditions": None,
        "stay_days": (destination.departure_date - destination.arrival_date).days + 1,
    }
    if location:
        summary["coordinates"] = {"latitude": location["latitude"], "longitude": location["longitude"]}
        summary["timezone"] = location.get("timezone")
    if weather:
        summary["timezone"] = weather["timezone"] or summary["timezone"]
        if weather["current"]:
            summary["current_temperature"] = weather["current"]["temperature"]
            summary["current_conditions"] = weather["current"]["conditions"]
    return summary


def build_destination_details(destination, internal_data):
    errors = {}
    location = weather = country = None

    try:
        location = resolve_location(destination)
    except ExternalAPIError as error:
        errors["geolocation"] = str(error.detail)

    if location:
        try:
            weather = open_meteo.get_weather(
                location["latitude"],
                location["longitude"],
                destination.arrival_date,
                destination.departure_date,
            )
        except ExternalAPIError as error:
            errors["weather"] = str(error.detail)

    try:
        if destination.country_code:
            country = countries.get_country(destination.country_code)
        else:
            country = countries.find_country_by_name(destination.country)
    except ExternalAPIError as error:
        errors["country"] = str(error.detail)

    return {
        "destination": internal_data,
        "location": location,
        "weather": weather,
        "country": country,
        "summary": build_summary(destination, location, weather, country),
        "sources": {
            "postgresql": "ok",
            "open_meteo_geocoding": "erreur" if "geolocation" in errors else "ok",
            "open_meteo_forecast": "erreur" if "weather" in errors else ("ok" if weather else "ignore"),
            "countries_graphql": "erreur" if "country" in errors else "ok",
        },
        "errors": errors,
    }
