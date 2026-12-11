import logging

import requests
from django.conf import settings

from .exceptions import ExternalAPIError, ExternalServiceUnavailable

logger = logging.getLogger("integrations")


def call_external(method, url, service, **kwargs):
    kwargs.setdefault("timeout", settings.EXTERNAL_API_TIMEOUT)
    kwargs.setdefault("headers", {}).setdefault("User-Agent", "TravelHub/1.0 (projet INF37407)")
    try:
        response = requests.request(method, url, **kwargs)
    except (requests.Timeout, requests.ConnectionError) as error:
        logger.warning("%s inaccessible : %s", service, error)
        raise ExternalServiceUnavailable(f"Le service {service} est temporairement inaccessible.")
    except requests.RequestException as error:
        logger.warning("%s : erreur de requête : %s", service, error)
        raise ExternalAPIError(f"Erreur lors de l'appel au service {service}.")

    if response.status_code >= 500 or response.status_code == 429:
        raise ExternalServiceUnavailable(f"Le service {service} est temporairement inaccessible.")
    if response.status_code >= 400:
        raise ExternalAPIError(f"Le service {service} a refusé la requête (code {response.status_code}).")
    try:
        return response.json()
    except ValueError:
        raise ExternalAPIError(f"Le service {service} a renvoyé une réponse illisible.")
