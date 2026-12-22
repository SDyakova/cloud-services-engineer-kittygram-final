from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from cats.models import Cat

User = get_user_model()


class CatsApiTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword123',
        )
        self.token = Token.objects.create(user=self.user)
        self.client = APIClient()
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Token {self.token.key}'
        )

    def test_cats_list_requires_auth(self):
        """Список котов недоступен без авторизации."""
        guest_client = APIClient()
        response = guest_client.get('/api/cats/')
        self.assertEqual(response.status_code, HTTPStatus.UNAUTHORIZED)

    def test_cats_list_available(self):
        """Авторизованный пользователь получает список котов."""
        response = self.client.get('/api/cats/')
        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_cat_creation(self):
        """Авторизованный пользователь может создать кота."""
        data = {
            'name': 'Барсик',
            'color': '#FFFFFF',
            'birth_year': 2020,
        }
        response = self.client.post('/api/cats/', data=data, format='json')
        self.assertEqual(response.status_code, HTTPStatus.CREATED)
        self.assertTrue(Cat.objects.filter(name='Барсик').exists())
