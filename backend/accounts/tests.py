from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase

from .models import User

PASSWORD = "Voyage-Secret-2026"


class AuthTests(APITestCase):
    def setUp(self):
        cache.clear()

    def register(self, **overrides):
        data = {
            "username": "marie",
            "email": "marie@test.ca",
            "password": PASSWORD,
            "password_confirm": PASSWORD,
        }
        data.update(overrides)
        return self.client.post("/api/auth/register/", data, format="json")

    def test_register_and_login(self):
        response = self.register()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)

        response = self.client.post("/api/auth/token/", {"username": "marie", "password": PASSWORD}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        me = self.client.get("/api/auth/me/")
        self.assertEqual(me.data["email"], "marie@test.ca")

    def test_password_is_hashed(self):
        self.register()
        self.assertNotEqual(User.objects.get(username="marie").password, PASSWORD)

    def test_register_validation(self):
        self.assertEqual(self.register(password_confirm="autre").status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            self.register(password="1234", password_confirm="1234").status_code, status.HTTP_400_BAD_REQUEST
        )
        self.register()
        response = self.register(username="marie2", email="MARIE@test.ca")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_wrong_credentials(self):
        self.register()
        response = self.client.post("/api/auth/token/", {"username": "marie", "password": "mauvais"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_invalid_token_is_rejected(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer faux.jeton.jwt")
        self.assertEqual(self.client.get("/api/auth/me/").status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_blacklists_refresh_token(self):
        self.register()
        tokens = self.client.post("/api/auth/token/", {"username": "marie", "password": PASSWORD}, format="json").data
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        response = self.client.post("/api/auth/logout/", {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(response.status_code, status.HTTP_205_RESET_CONTENT)
        response = self.client.post("/api/auth/token/refresh/", {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_username_cannot_be_changed(self):
        self.register()
        user = User.objects.get(username="marie")
        self.client.force_authenticate(user)
        self.client.patch("/api/auth/me/", {"username": "admin", "bio": "Voyageuse"}, format="json")
        user.refresh_from_db()
        self.assertEqual(user.username, "marie")
        self.assertEqual(user.bio, "Voyageuse")
