from datetime import date

from rest_framework import status

from trips.models import Activity, Destination, Participation, Trip

from .base import TravelHubTestCase


class AuthenticationRequiredTests(TravelHubTestCase):
    def test_anonymous_requests_are_rejected(self):
        for url in ["/api/trips/", "/api/destinations/", "/api/activities/", "/api/participations/"]:
            self.assertEqual(self.client.get(url).status_code, status.HTTP_401_UNAUTHORIZED, url)


class TripApiTests(TravelHubTestCase):
    def setUp(self):
        super().setUp()
        self.login(self.owner)

    def test_create_trip_adds_owner_participation(self):
        response = self.client.post(
            "/api/trips/",
            {"title": "Islande", "start_date": "2027-07-01", "end_date": "2027-07-10", "status": "planned"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["my_role"], "owner")
        trip = Trip.objects.get(pk=response.data["id"])
        self.assertTrue(trip.participations.filter(user=self.owner, role=Participation.Role.OWNER).exists())

    def test_create_trip_with_itinerary(self):
        payload = {
            "title": "Portugal",
            "start_date": "2027-06-01",
            "end_date": "2027-06-10",
            "itinerary": [
                {
                    "city": "Lisbonne", "country": "Portugal",
                    "arrival_date": "2027-06-01", "departure_date": "2027-06-05",
                    "activities": [{"name": "Tram 28", "category": "culture", "date": "2027-06-02", "cost": "3.50"}],
                },
                {"city": "Porto", "country": "Portugal", "arrival_date": "2027-06-06", "departure_date": "2027-06-10"},
            ],
        }
        response = self.client.post("/api/trips/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["destinations_count"], 2)
        self.assertEqual(response.data["activities_count"], 1)
        self.assertEqual(response.data["total_cost"], "3.50")

    def test_invalid_itinerary_creates_nothing(self):
        payload = {
            "title": "Erreur", "start_date": "2027-06-01", "end_date": "2027-06-10",
            "itinerary": [
                {
                    "city": "Lisbonne", "country": "Portugal",
                    "arrival_date": "2027-06-01", "departure_date": "2027-06-05",
                    "activities": [{"name": "Hors dates", "date": "2027-06-08"}],
                }
            ],
        }
        count = Trip.objects.count()
        response = self.client.post("/api/trips/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("itinerary[0]", response.data)
        self.assertEqual(Trip.objects.count(), count)

    def test_trip_dates_are_validated(self):
        response = self.client.post(
            "/api/trips/", {"title": "X", "start_date": "2027-07-10", "end_date": "2027-07-01"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", response.data)

    def test_trip_cannot_shrink_around_existing_destinations(self):
        response = self.client.patch(f"/api/trips/{self.trip.id}/", {"start_date": "2027-04-03"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_status_is_rejected(self):
        response = self.client.patch(f"/api/trips/{self.trip.id}/", {"status": "vacances"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_update_delete(self):
        response = self.client.get(f"/api/trips/{self.trip.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["destinations"]), 1)
        self.assertEqual(len(response.data["participations"]), 3)

        response = self.client.patch(f"/api/trips/{self.trip.id}/", {"title": "Japon 2027"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Japon 2027")

        response = self.client.delete(f"/api/trips/{self.trip.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Trip.objects.filter(pk=self.trip.id).exists())

    def test_unknown_trip_returns_404(self):
        self.assertEqual(self.client.get("/api/trips/99999/").status_code, status.HTTP_404_NOT_FOUND)

    def test_filters_and_ordering(self):
        Trip.objects.create(
            owner=self.owner, title="Plage", start_date=date(2027, 1, 1), end_date=date(2027, 1, 5), status="completed"
        )
        response = self.client.get("/api/trips/?status=completed")
        self.assertEqual([t["title"] for t in response.data["results"]], ["Plage"])

        response = self.client.get("/api/trips/?ordering=-start_date")
        self.assertEqual(response.data["results"][0]["title"], "Voyage au Japon")

        response = self.client.get("/api/trips/?country=japon")
        self.assertEqual(response.data["count"], 1)

        response = self.client.get("/api/trips/?search=kyoto")
        self.assertEqual(response.data["count"], 1)

        response = self.client.get("/api/trips/?start_after=2027-03-01&max_budget=5000")
        self.assertEqual(response.data["count"], 1)

    def test_summary_aggregates(self):
        Activity.objects.create(destination=self.destination, name="Sushi", category="gastronomy", date=date(2027, 4, 3), cost="120")
        response = self.client.get(f"/api/trips/{self.trip.id}/summary/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(str(response.data["total_cost"]), "120.00")
        self.assertEqual(str(response.data["remaining_budget"]), "3880.00")
        self.assertEqual(response.data["participants"], 3)
        self.assertEqual(response.data["by_category"][0]["category"], "gastronomy")

    def test_stats(self):
        response = self.client.get("/api/trips/stats/")
        self.assertEqual(response.data["trips"], 1)
        self.assertEqual(response.data["by_status"], {"draft": 1})

    def test_duplicate_shifts_dates(self):
        response = self.client.post(
            f"/api/trips/{self.trip.id}/duplicate/", {"start_date": "2028-04-01"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        copy = Trip.objects.get(pk=response.data["id"])
        self.assertEqual(copy.end_date, date(2028, 4, 14))
        self.assertEqual(copy.destinations.get().activities.get().date, date(2028, 4, 2))
        self.assertEqual(copy.status, Trip.Status.DRAFT)


class DestinationAndActivityApiTests(TravelHubTestCase):
    def setUp(self):
        super().setUp()
        self.login(self.owner)

    def test_destination_crud(self):
        response = self.client.post(
            "/api/destinations/",
            {"trip": self.trip.id, "city": "Kyoto", "country": "Japon", "arrival_date": "2027-04-08", "departure_date": "2027-04-14"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        destination_id = response.data["id"]

        response = self.client.get(f"/api/destinations/?trip={self.trip.id}&ordering=-arrival_date")
        self.assertEqual(response.data["results"][0]["city"], "Kyoto")

        response = self.client.patch(f"/api/destinations/{destination_id}/", {"notes": "Ryokan"}, format="json")
        self.assertEqual(response.data["notes"], "Ryokan")

        self.assertEqual(self.client.delete(f"/api/destinations/{destination_id}/").status_code, status.HTTP_204_NO_CONTENT)

    def test_destination_outside_trip_dates(self):
        response = self.client.post(
            "/api/destinations/",
            {"trip": self.trip.id, "city": "Kyoto", "country": "Japon", "arrival_date": "2027-04-10", "departure_date": "2027-04-20"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("departure_date", response.data)

    def test_destination_cannot_move_to_another_trip(self):
        other = Trip.objects.create(owner=self.owner, title="Autre", start_date=date(2027, 4, 1), end_date=date(2027, 4, 30))
        Participation.objects.create(trip=other, user=self.owner, role="owner")
        response = self.client.patch(f"/api/destinations/{self.destination.id}/", {"trip": other.id}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_changing_city_resets_geolocation(self):
        Destination.objects.filter(pk=self.destination.pk).update(latitude=35.68, longitude=139.69, country_code="JP")
        self.client.patch(f"/api/destinations/{self.destination.id}/", {"city": "Osaka"}, format="json")
        self.destination.refresh_from_db()
        self.assertIsNone(self.destination.latitude)
        self.assertEqual(self.destination.country_code, "")

    def test_activity_crud_and_validation(self):
        response = self.client.post(
            "/api/activities/",
            {"destination": self.destination.id, "name": "Shibuya", "category": "shopping", "date": "2027-04-03", "cost": "50"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["trip"], self.trip.id)

        response = self.client.post(
            "/api/activities/",
            {"destination": self.destination.id, "name": "Trop tard", "date": "2027-04-12"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("date", response.data)

        response = self.client.post(
            "/api/activities/",
            {"destination": self.destination.id, "name": "Négatif", "date": "2027-04-03", "cost": "-1"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cost", response.data)

    def test_activity_filters(self):
        Activity.objects.create(destination=self.destination, name="Ramen", category="gastronomy", date=date(2027, 4, 4), cost="15")
        response = self.client.get("/api/activities/?category=gastronomy&min_cost=10")
        self.assertEqual([a["name"] for a in response.data["results"]], ["Ramen"])
        response = self.client.get(f"/api/activities/?trip={self.trip.id}&ordering=-cost")
        self.assertEqual(response.data["results"][0]["name"], "Ramen")

    def test_destination_shrink_blocked_by_activity(self):
        response = self.client.patch(
            f"/api/destinations/{self.destination.id}/", {"arrival_date": "2027-04-03"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ImageUrlTests(TravelHubTestCase):
    def test_trip_cover_image_url_can_be_set(self):
        self.login(self.owner)
        url = "https://exemple.supabase.co/storage/v1/object/public/travelhub-images/trips/1/photo.jpg"
        response = self.client.patch(f"/api/trips/{self.trip.id}/", {"cover_image_url": url}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["cover_image_url"], url)

    def test_invalid_image_url_is_rejected(self):
        self.login(self.owner)
        response = self.client.patch(
            f"/api/destinations/{self.destination.id}/", {"image_url": "pas-une-url"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("image_url", response.data)
