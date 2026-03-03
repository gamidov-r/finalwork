# users/tests.py

from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from rest_framework_simplejwt.tokens import RefreshToken  # Добавляем импорт
from .models import User, AuthCode


class ModelTests(TestCase):
    """Тесты моделей"""

    def setUp(self):
        self.user1 = User.objects.create_user(phone="+79001111111")
        self.user2 = User.objects.create_user(phone="+79002222222")

    def test_user_creation(self):
        """Тест создания пользователя"""
        user = User.objects.create_user(phone="+79003333333")
        self.assertEqual(user.phone, "+79003333333")
        self.assertIsNotNone(user.invite_code)
        self.assertEqual(len(user.invite_code), 6)

    def test_invite_relationship(self):
        """Тест инвайта"""
        self.user1.invited_by = self.user2
        self.user1.save()

        self.assertEqual(self.user1.invited_by, self.user2)
        self.assertEqual(self.user2.invited_users.count(), 1)

    def test_auth_code(self):
        """Тест кода подтверждения"""
        code = AuthCode.objects.create(phone="+79001111111")
        self.assertEqual(len(code.code), 4)
        self.assertFalse(code.is_verified)
        self.assertFalse(code.is_expired)


class APITests(APITestCase):
    """Тесты API запросов"""

    def setUp(self):
        # Создание пользователя
        self.user = User.objects.create_user(phone="+79001111111")
        AuthCode.objects.create(phone="+79001111111", code="1234")

        # Создание модератора
        self.moderator = User.objects.create_user(phone="+79002222222")
        self.moderator.is_staff = True
        self.moderator.save()
        AuthCode.objects.create(phone="+79002222222", code="5678")

        # Создание второго пользователя
        self.other_user = User.objects.create_user(phone="+79003333333")

    def get_token_for_user(self, user):
        """Получения токена"""
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token)

    def test_request_code(self):
        """Тест запроса кода"""
        url = reverse("users:request-code")
        data = {"phone": "+79004444444"}
        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "Код подтверждения отправлен")

    def test_request_code_with_invite(self):
        """Тест запроса кода с инвайтом"""
        url = reverse("users:request-code")
        data = {"phone": "+79004444444", "invite_code": self.user.invite_code}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_verify_code(self):
        """Тест подтверждения кода"""
        url = reverse("users:verify-code")
        data = {"phone": "+79001111111", "code": "1234"}
        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "Успешная авторизация")
        self.assertIn("tokens", response.data)

    def test_verify_code_with_invite(self):
        """Тест подтверждения кода с активацией инвайта"""
        # Запрос инвайта
        request_url = reverse("users:request-code")
        request_data = {"phone": "+79004444444", "invite_code": self.user.invite_code}
        self.client.post(request_url, request_data, format="json")

        AuthCode.objects.create(phone="+79004444444", code="9012")

        verify_url = reverse("users:verify-code")
        verify_data = {"phone": "+79004444444", "code": "9012"}
        response = self.client.post(verify_url, verify_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        new_user = User.objects.get(phone="+79004444444")
        self.assertEqual(new_user.invited_by, self.user)

    def test_my_profile(self):
        """Тест своего профиля"""
        token = self.get_token_for_user(self.user)

        url = reverse("users:profile")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["phone"], "+79001111111")

    def test_other_profile_as_moderator(self):
        """Тест просмотра чужого профиля модератором"""
        token = self.get_token_for_user(self.moderator)

        url = reverse("users:profile-detail", args=[self.other_user.id])
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["phone"], "+79003333333")

    def test_other_profile_as_regular_user(self):
        """Тест просмотра чужого профиля обычным пользователем"""
        token = self.get_token_for_user(self.user)

        url = reverse("users:profile-detail", args=[self.other_user.id])
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_list_as_moderator(self):
        """Тест списка пользователей для модератора"""
        token = self.get_token_for_user(self.moderator)

        # Запрашиваем список пользователей
        url = reverse("users:profiles")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("count", response.data)
        self.assertIn("results", response.data)
        self.assertIn("next", response.data)
        self.assertIn("previous", response.data)

    def test_user_list_as_regular_user(self):
        """Тест списка пользователей для обычного пользователя"""
        token = self.get_token_for_user(self.user)

        url = reverse("users:profiles")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_activate_invite(self):
        """Тест активации инвайт-кода"""
        token = self.get_token_for_user(self.user)

        url = reverse("users:activate-invite")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.post(url, {"invite_code": self.moderator.invite_code}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "Инвайт-код успешно активирован")

        self.user.refresh_from_db()
        self.assertEqual(self.user.invited_by, self.moderator)

    def test_activate_own_invite(self):
        """Тест активации своего инвайта"""
        token = self.get_token_for_user(self.user)

        url = reverse("users:activate-invite")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.post(url, {"invite_code": self.user.invite_code}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ModeratorTests(APITestCase):
    """Тесты для модераторов"""

    def setUp(self):
        self.moderator = User.objects.create_user(phone="+79001111111")
        self.moderator.is_staff = True
        self.moderator.save()

        self.user = User.objects.create_user(phone="+79002222222")

        self.token = self.get_token_for_user(self.moderator)

    def get_token_for_user(self, user):
        """Получения токена"""
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token)

    def test_moderator_can_see_all_users(self):
        """Модератор может видеть список всех пользователей"""
        url = reverse("users:profiles")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)  # модератор + обычный пользователь

    def test_moderator_can_see_other_profile(self):
        """Модератор может видеть профиль другого пользователя"""
        url = reverse("users:profile-detail", args=[self.user.id])
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["phone"], "+79002222222")
