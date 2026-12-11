from django.conf import settings
from django.core.cache import cache

from .exceptions import ExternalAPIError, LocationNotFound
from .http import call_external

SERVICE = "Countries GraphQL"

COUNTRY_FIELDS = """
    code
    name
    native
    capital
    emoji
    currency
    currencies
    phone
    continent { code name }
    languages { code name native }
"""

COUNTRY_BY_CODE = f"""
query CountryByCode($code: ID!) {{
  country(code: $code) {{ {COUNTRY_FIELDS} }}
}}
"""

COUNTRY_BY_NAME = f"""
query CountryByName($name: String!) {{
  countries(filter: {{ name: {{ eq: $name }} }}) {{ {COUNTRY_FIELDS} }}
}}
"""


def run_query(query, variables):
    data = call_external(
        "POST",
        settings.COUNTRIES_GRAPHQL_URL,
        SERVICE,
        json={"query": query, "variables": variables},
    )
    if data.get("errors"):
        message = data["errors"][0].get("message", "erreur inconnue")
        raise ExternalAPIError(f"Le service {SERVICE} a renvoyé une erreur : {message}")
    return data.get("data") or {}


def to_country_info(raw):
    return {
        "code": raw["code"],
        "name": raw["name"],
        "native_name": raw.get("native"),
        "capital": raw.get("capital"),
        "emoji": raw.get("emoji"),
        "phone_prefix": raw.get("phone"),
        "continent": raw.get("continent") or {},
        "currency": raw.get("currency"),
        "currencies": raw.get("currencies") or [],
        "languages": raw.get("languages") or [],
    }


def get_country(code):
    code = (code or "").strip().upper()
    if len(code) != 2 or not code.isalpha():
        raise LocationNotFound("Le code de pays doit contenir deux lettres (ISO 3166-1 alpha-2).")

    cache_key = f"country:{code}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    raw = run_query(COUNTRY_BY_CODE, {"code": code}).get("country")
    if not raw:
        raise LocationNotFound(f"Aucun pays ne correspond au code « {code} ».")
    info = to_country_info(raw)
    cache.set(cache_key, info, settings.EXTERNAL_API_CACHE_SECONDS)
    return info


def find_country_by_name(name):
    name = (name or "").strip()
    if not name:
        raise LocationNotFound("Le nom du pays est obligatoire.")
    results = run_query(COUNTRY_BY_NAME, {"name": name.title()}).get("countries") or []
    if not results:
        raise LocationNotFound(f"Aucun pays nommé « {name} » n'a été trouvé.")
    return to_country_info(results[0])
