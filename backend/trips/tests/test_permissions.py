from rest_framework import status

from trips.models import Participation, Trip

from .base import TravelHubTestCase


class BrokenAccessControlTests(TravelHubTestCase):
    def test_stranger_cannot_see_or_modify_trip(self):
        self.login(self.stranger)
        self.assertEqual(self.client.get("/api/trips/").data["count"], 0)
        url = f"/api/trips/{self.trip.id}/"
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.patch(url, {"title": "Piraté"}, format="json").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.get(f"/api/destinations/{self.destination.id}/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.get(f"/api/activities/{self.activity.id}/").status_code, status.HTTP_404_NOT_FOUND)
        self.trip.refresh_from_db()
        self.assertEqual(self.trip.title, "Voyage au Japon")

    def test_stranger_cannot_attach_destination_to_foreign_trip(self):
        self.login(self.stranger)
        response = self.client.post(
            "/api/destinations/",
            {"trip": self.trip.id, "city": "X", "country": "Y", "arrival_date": "2027-04-01", "departure_date": "2027-04-02"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("trip", response.data)

    def test_viewer_can_read_but_not_write(self):
        self.login(self.viewer)
        self.assertEqual(self.client.get(f"/api/trips/{self.trip.id}/").status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.client.patch(f"/api/trips/{self.trip.id}/", {"title": "X"}, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.patch(f"/api/activities/{self.activity.id}/", {"cost": "10"}, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )
        response = self.client.post(
            "/api/activities/",
            {"destination": self.destination.id, "name": "X", "date": "2027-04-02"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_editor_can_edit_content_but_not_delete_trip(self):
        self.login(self.editor)
        response = self.client.patch(f"/api/destinations/{self.destination.id}/", {"notes": "Shinjuku"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.client.patch(f"/api/trips/{self.trip.id}/", {"status": "planned"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.delete(f"/api/trips/{self.trip.id}/").status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Trip.objects.filter(pk=self.trip.id).exists())


class ParticipationTests(TravelHubTestCase):
    def test_owner_adds_participant(self):
        self.login(self.owner)
        response = self.client.post(
            "/api/participations/", {"trip": self.trip.id, "username": "stranger", "role": "viewer"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.trip.role_of(self.stranger), "viewer")

    def test_duplicate_participant_rejected(self):
        self.login(self.owner)
        response = self.client.post(
            "/api/participations/", {"trip": self.trip.id, "username": "viewer", "role": "editor"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_owner_role_cannot_be_granted(self):
        self.login(self.owner)
        response = self.client.post(
            "/api/participations/", {"trip": self.trip.id, "username": "stranger", "role": "owner"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_editor_cannot_manage_participants(self):
        self.login(self.editor)
        response = self.client.post(
            "/api/participations/", {"trip": self.trip.id, "username": "stranger"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        viewer_participation = self.trip.participations.get(user=self.viewer)
        response = self.client.patch(f"/api/participations/{viewer_participation.id}/", {"role": "editor"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_changes_role(self):
        self.login(self.owner)
        participation = self.trip.participations.get(user=self.viewer)
        response = self.client.patch(f"/api/participations/{participation.id}/", {"role": "editor"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.trip.role_of(self.viewer), "editor")

    def test_participant_can_leave(self):
        self.login(self.viewer)
        participation = self.trip.participations.get(user=self.viewer)
        self.assertEqual(self.client.delete(f"/api/participations/{participation.id}/").status_code, status.HTTP_204_NO_CONTENT)
        self.assertIsNone(self.trip.role_of(self.viewer))

    def test_owner_cannot_be_removed(self):
        self.login(self.owner)
        participation = self.trip.participations.get(user=self.owner)
        self.assertEqual(self.client.delete(f"/api/participations/{participation.id}/").status_code, status.HTTP_403_FORBIDDEN)

    def test_transfer_ownership(self):
        self.login(self.owner)
        response = self.client.post(f"/api/trips/{self.trip.id}/transfer-ownership/", {"username": "editor"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.trip.refresh_from_db()
        self.assertEqual(self.trip.owner, self.editor)
        self.assertEqual(self.trip.role_of(self.owner), Participation.Role.EDITOR)

    def test_transfer_to_non_participant_rejected(self):
        self.login(self.owner)
        response = self.client.post(f"/api/trips/{self.trip.id}/transfer-ownership/", {"username": "stranger"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
