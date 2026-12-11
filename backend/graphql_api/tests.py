import json
from unittest import mock

from rest_framework_simplejwt.tokens import RefreshToken

from trips.models import Destination, Trip
from trips.tests.base import PASSWORD, TravelHubTestCase


class GraphQLTests(TravelHubTestCase):
    def run_query(self, query, variables=None, user=None, token=None):
        headers = {}
        if user:
            token = str(RefreshToken.for_user(user).access_token)
        if token:
            headers["HTTP_AUTHORIZATION"] = f"Bearer {token}"
        response = self.client.generic(
            "POST", "/graphql/", json.dumps({"query": query, "variables": variables or {}}),
            content_type="application/json", **headers,
        )
        return response, response.json()

    def test_authentication_is_required(self):
        _, body = self.run_query("{ trips { id } }")
        self.assertIn("Authentification requise", body["errors"][0]["message"])

    def test_invalid_token_returns_401(self):
        response, _ = self.run_query("{ me { id } }", token="faux")
        self.assertEqual(response.status_code, 401)

    def test_token_auth_mutation(self):
        query = "mutation($u: String!, $p: String!) { tokenAuth(username: $u, password: $p) { access user { username } } }"
        _, body = self.run_query(query, {"u": "owner", "p": PASSWORD})
        access = body["data"]["tokenAuth"]["access"]
        _, body = self.run_query("{ me { username email } }", token=access)
        self.assertEqual(body["data"]["me"], {"username": "owner", "email": "owner@test.ca"})

    def test_nested_query_selects_only_requested_fields(self):
        query = """
        { trips { title myRole totalCost destinations { city activities { name categoryLabel } } } }
        """
        _, body = self.run_query(query, user=self.viewer)
        trip = body["data"]["trips"][0]
        self.assertEqual(trip["myRole"], "viewer")
        self.assertEqual(trip["destinations"][0]["activities"][0], {"name": "Temple Senso-ji", "categoryLabel": "Culture"})
        self.assertNotIn("description", trip)

    def test_stranger_sees_nothing(self):
        _, body = self.run_query("{ trips { id } }", user=self.stranger)
        self.assertEqual(body["data"]["trips"], [])
        _, body = self.run_query(f'{{ trip(id: "{self.trip.id}") {{ title }} }}', user=self.stranger)
        self.assertIn("introuvable", body["errors"][0]["message"])

    def test_filters_arguments(self):
        Trip.objects.create(owner=self.owner, title="Plage", start_date="2027-01-01", end_date="2027-01-03", status="completed")
        _, body = self.run_query('{ trips(status: ["completed"]) { title } }', user=self.owner)
        self.assertEqual(body["data"]["trips"], [{"title": "Plage"}])
        _, body = self.run_query('{ activities(category: ["culture"], tripId: "%s") { name } }' % self.trip.id, user=self.owner)
        self.assertEqual(len(body["data"]["activities"]), 1)
        _, body = self.run_query('{ trips(orderBy: "password") { title } }', user=self.owner)
        self.assertIn("Tri invalide", body["errors"][0]["message"])

    def test_create_trip_with_itinerary(self):
        query = """
        mutation($input: TripInput!, $itinerary: [ItineraryInput!]) {
          createTrip(input: $input, itinerary: $itinerary) {
            trip { id title destinationsCount activitiesCount }
            errors { field messages }
          }
        }
        """
        variables = {
            "input": {"title": "Mexique", "startDate": "2027-02-01", "endDate": "2027-02-10", "status": "planned"},
            "itinerary": [{
                "city": "Oaxaca", "country": "Mexique", "arrivalDate": "2027-02-01", "departureDate": "2027-02-10",
                "activities": [{"name": "Monte Albán", "category": "culture", "date": "2027-02-03", "cost": "12.50"}],
            }],
        }
        _, body = self.run_query(query, variables, user=self.owner)
        result = body["data"]["createTrip"]
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["trip"]["destinationsCount"], 1)
        self.assertEqual(result["trip"]["activitiesCount"], 1)

    def test_mutation_returns_validation_errors(self):
        query = """
        mutation($input: TripInput!) { createTrip(input: $input) { trip { id } errors { field messages } } }
        """
        _, body = self.run_query(query, {"input": {"title": "X", "startDate": "2027-02-10", "endDate": "2027-02-01"}}, user=self.owner)
        self.assertIsNone(body["data"]["createTrip"]["trip"])
        self.assertEqual(body["data"]["createTrip"]["errors"][0]["field"], "end_date")

    def test_viewer_cannot_update_or_delete(self):
        query = 'mutation { updateTrip(id: "%s", input: {title: "X"}) { trip { title } } }' % self.trip.id
        _, body = self.run_query(query, user=self.viewer)
        self.assertIn("droit", body["errors"][0]["message"])
        query = 'mutation { deleteActivity(id: "%s") { ok } }' % self.activity.id
        _, body = self.run_query(query, user=self.viewer)
        self.assertIn("errors", body)

    def test_editor_cannot_delete_trip(self):
        query = 'mutation { deleteTrip(id: "%s") { ok } }' % self.trip.id
        _, body = self.run_query(query, user=self.editor)
        self.assertIn("propriétaire", body["errors"][0]["message"])
        self.assertTrue(Trip.objects.filter(pk=self.trip.id).exists())

    def test_destination_and_activity_mutations(self):
        query = """
        mutation($input: DestinationInput!) { createDestination(input: $input) { destination { id city } errors { field } } }
        """
        variables = {"input": {"tripId": self.trip.id, "city": "Kyoto", "country": "Japon", "arrivalDate": "2027-04-08", "departureDate": "2027-04-14"}}
        _, body = self.run_query(query, variables, user=self.editor)
        destination_id = body["data"]["createDestination"]["destination"]["id"]

        query = """
        mutation($input: ActivityMutationInput!) { createActivity(input: $input) { activity { id } errors { field messages } } }
        """
        _, body = self.run_query(query, {"input": {"destinationId": destination_id, "name": "Fushimi Inari", "date": "2027-04-20"}}, user=self.editor)
        self.assertEqual(body["data"]["createActivity"]["errors"][0]["field"], "date")

        query = 'mutation { deleteDestination(id: "%s") { ok } }' % destination_id
        _, body = self.run_query(query, user=self.editor)
        self.assertTrue(body["data"]["deleteDestination"]["ok"])
        self.assertFalse(Destination.objects.filter(pk=destination_id).exists())

    def test_participant_mutations(self):
        query = 'mutation { addParticipant(tripId: "%s", username: "stranger", role: "editor") { participation { roleLabel } errors { field } } }' % self.trip.id
        _, body = self.run_query(query, user=self.owner)
        self.assertEqual(body["data"]["addParticipant"]["participation"]["roleLabel"], "Éditeur")
        _, body = self.run_query(query, user=self.owner)
        self.assertEqual(body["data"]["addParticipant"]["errors"][0]["field"], "username")

    def test_depth_limit(self):
        query = "{ trips { destinations { trip { destinations { trip { destinations { trip { destinations { trip { id } } } } } } } } } }"
        _, body = self.run_query(query, user=self.owner)
        self.assertIn("exceeds maximum operation depth", body["errors"][0]["message"])

    @mock.patch("integrations.aggregator.countries.get_country")
    @mock.patch("integrations.aggregator.open_meteo.get_weather")
    @mock.patch("integrations.aggregator.open_meteo.geocode")
    def test_destination_details(self, geocode, weather, country):
        geocode.return_value = {"name": "Tokyo", "latitude": 35.68, "longitude": 139.69, "country": "Japon", "country_code": "JP"}
        weather.return_value = {"timezone": "Asia/Tokyo", "period": "sejour", "note": None, "units": {}, "current": None, "daily": []}
        country.return_value = {
            "code": "JP", "name": "Japan", "capital": "Tokyo", "currency": "JPY", "emoji": "🇯🇵",
            "continent": {"code": "AS", "name": "Asia"}, "languages": [{"code": "ja", "name": "Japanese"}],
        }
        query = '{ destinationDetails(id: "%s") { destination { city } country { capital continent { name } } weather { timezone } errors } }' % self.destination.id
        _, body = self.run_query(query, user=self.viewer)
        details = body["data"]["destinationDetails"]
        self.assertEqual(details["country"]["continent"]["name"], "Asia")
        self.assertEqual(details["weather"]["timezone"], "Asia/Tokyo")
        self.assertEqual(details["errors"], {})
