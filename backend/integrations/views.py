from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import permissions, serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from . import countries, open_meteo


class GeocodeQuery(serializers.Serializer):
    city = serializers.CharField(max_length=120)
    country = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")


class WeatherQuery(serializers.Serializer):
    latitude = serializers.FloatField(min_value=-90, max_value=90)
    longitude = serializers.FloatField(min_value=-180, max_value=180)
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)

    def validate(self, attrs):
        if attrs.get("start_date") and attrs.get("end_date") and attrs["end_date"] < attrs["start_date"]:
            raise serializers.ValidationError({"end_date": "La date de fin doit suivre la date de début."})
        return attrs


class GeocodeView(APIView):
    @swagger_auto_schema(query_serializer=GeocodeQuery, responses={200: "Localisation", 404: "Introuvable", 503: "Service indisponible"})
    def get(self, request):
        params = GeocodeQuery(data=request.query_params)
        params.is_valid(raise_exception=True)
        return Response(open_meteo.geocode(params.validated_data["city"], params.validated_data["country"]))


class WeatherView(APIView):
    @swagger_auto_schema(query_serializer=WeatherQuery, responses={200: "Météo", 404: "Aucune donnée", 503: "Service indisponible"})
    def get(self, request):
        params = WeatherQuery(data=request.query_params)
        params.is_valid(raise_exception=True)
        data = params.validated_data
        return Response(
            open_meteo.get_weather(data["latitude"], data["longitude"], data.get("start_date"), data.get("end_date"))
        )


class CountryView(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(
        manual_parameters=[openapi.Parameter("code", openapi.IN_PATH, type=openapi.TYPE_STRING, description="Code ISO à 2 lettres")],
        responses={200: "Pays", 404: "Introuvable", 503: "Service indisponible"},
    )
    def get(self, request, code):
        return Response(countries.get_country(code))
