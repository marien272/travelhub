from rest_framework import status
from rest_framework.exceptions import APIException


class ExternalAPIError(APIException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "Le service externe a renvoyé une réponse invalide."
    default_code = "external_api_error"


class ExternalServiceUnavailable(ExternalAPIError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "Le service externe est temporairement inaccessible."
    default_code = "external_service_unavailable"


class LocationNotFound(ExternalAPIError):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "La destination n'a pas pu être identifiée."
    default_code = "location_not_found"


class NoDataAvailable(ExternalAPIError):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Aucune donnée n'est disponible pour cette requête."
    default_code = "no_data_available"
