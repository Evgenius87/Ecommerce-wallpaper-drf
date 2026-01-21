import unittest
from unittest.mock import patch, MagicMock, Mock
import jwt
import requests

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory
from rest_framework.exceptions import NotAuthenticated

from api.v1.users.services.auth0backend import Auth0Authentication

User = get_user_model()


class Auth0AuthenticationTestCase(TestCase):
    """
    Test suite for the Auth0Authentication class.
    """

    def setUp(self):
        """
        Set up the test environment before each test.
        """
        self.auth = Auth0Authentication()
        self.factory = APIRequestFactory()
        # Створюємо тестового користувача
        self.user = User.objects.create(
            username='testuser',
            email='test@example.com',
            auth0_id='auth0|12345678',
            first_name='Test',
            last_name='User'
        )
        # Готуємо тестові дані
        self.valid_token = 'valid.jwt.token'
        self.decoded_token = {
            'sub': 'auth0|12345678',
            'aud': 'backend_domain',
            'iss': 'auth0_domain',
            'exp': 999999999  # Далека дата в майбутньому
        }
        self.user_info = {
            'sub': 'auth0|12345678',
            'nickname': 'testuser',
            'name': 'Test User',
            'given_name': 'Test',
            'family_name': 'User',
            'email': 'test@example.com',
            'phone': '+1234567890'
        }

    @patch('api.v1.users.services.auth0backend.jwt_client')
    def test_get_jwt_key_success(self, mock_jwt_client):
        """
        Test successful retrieval of JWT key.
        """
        mock_key = MagicMock()
        mock_jwt_client.get_signing_key_from_jwt.return_value = mock_key

        key = self.auth.get_jwt_key(self.valid_token)

        mock_jwt_client.get_signing_key_from_jwt.assert_called_once_with(self.valid_token)
        self.assertEqual(key, mock_key)

    @patch('api.v1.users.services.auth0backend.jwt_client')
    def test_get_jwt_key_failure(self, mock_jwt_client):
        """
        Test error handling when retrieving JWT key fails.
        """
        mock_jwt_client.get_signing_key_from_jwt.side_effect = jwt.PyJWTError()

        with self.assertRaises(NotAuthenticated):
            self.auth.get_jwt_key(self.valid_token)

    @patch.object(Auth0Authentication, 'get_jwt_key')
    @patch('api.v1.users.services.auth0backend.jwt.decode')
    def test_authenticate_with_auth0_success(self, mock_decode, mock_get_jwt_key):
        """
        Test successful authentication with Auth0.
        """
        mock_key = MagicMock()
        mock_key.key = 'test_key'
        mock_get_jwt_key.return_value = mock_key
        mock_decode.return_value = self.decoded_token

        result = self.auth.authenticate_with_auth0(self.valid_token)

        mock_get_jwt_key.assert_called_once_with(self.valid_token)
        self.assertEqual(result, self.decoded_token)

    @patch.object(Auth0Authentication, 'get_jwt_key')
    @patch('api.v1.users.services.auth0backend.jwt.decode')
    def test_authenticate_with_auth0_failure(self, mock_decode, mock_get_jwt_key):
        """
        Test error handling when Auth0 authentication fails.
        """
        mock_key = MagicMock()
        mock_key.key = 'test_key'
        mock_get_jwt_key.return_value = mock_key
        mock_decode.side_effect = jwt.PyJWTError('Invalid token')

        with self.assertRaises(NotAuthenticated):
            self.auth.authenticate_with_auth0(self.valid_token)

    @patch('api.v1.users.services.auth0backend.requests.Session')
    def test_get_user_info_from_auth0_success(self, mock_session_class):
        """
        Test successful retrieval of user information from Auth0.
        """
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.json.return_value = self.user_info
        mock_session.get.return_value = mock_response
        mock_session_class.return_value = mock_session

        result = self.auth.get_user_info_from_auth0(self.valid_token)

        self.assertEqual(result, self.user_info)
        mock_session.get.assert_called_once()

    @patch('api.v1.users.services.auth0backend.requests.Session')
    def test_get_user_info_from_auth0_failure(self, mock_session_class):
        """
        Test error handling when retrieving user information from Auth0 fails.
        """
        mock_session = MagicMock()
        mock_session.get.side_effect = requests.RequestException('Connection error')
        mock_session_class.return_value = mock_session

        with self.assertRaises(NotAuthenticated):
            self.auth.get_user_info_from_auth0(self.valid_token)

    @patch.object(Auth0Authentication, 'get_user_info_from_auth0')
    def test_update_user_info(self, mock_get_user_info):
        """
        Test updating user information.
        """
        mock_get_user_info.return_value = self.user_info

        self.auth.update_user_info(self.user, self.valid_token, 'auth0|12345678')

        # Перевірка, що користувач був оновлений
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, self.user_info['email'])
        self.assertEqual(self.user.phone, self.user_info['phone'])

    @patch.object(Auth0Authentication, 'authenticate_with_auth0')
    @patch.object(Auth0Authentication, 'get_user_info_from_auth0')
    def test_authenticate_existing_user(self, mock_get_user_info, mock_authenticate):
        """
        Test authentication of an existing user.
        """
        mock_authenticate.return_value = self.decoded_token
        mock_get_user_info.return_value = self.user_info

        request = self.factory.get('/')
        request.META['HTTP_AUTHORIZATION'] = f'Bearer {self.valid_token}'

        user, _ = self.auth.authenticate(request)

        self.assertEqual(user, self.user)
        mock_authenticate.assert_called_once_with(self.valid_token)
        mock_get_user_info.assert_called_once_with(self.valid_token)

    @patch.object(Auth0Authentication, 'authenticate_with_auth0')
    @patch.object(Auth0Authentication, 'get_user_info_from_auth0')
    @patch.object(Auth0Authentication, 'update_user_info')
    def test_authenticate_new_user(self, mock_update_user_info, mock_get_user_info, mock_authenticate):
        """
        Test authentication and creation of a new user.
        """
        # Змінюємо auth0_id та username, щоб створився новий користувач з унікальним іменем
        new_user_info = self.user_info.copy()
        new_user_info['sub'] = 'auth0|87654321'
        new_user_info['nickname'] = 'newuser'  # Унікальне ім'я користувача

        mock_authenticate.return_value = self.decoded_token
        mock_get_user_info.return_value = new_user_info

        request = self.factory.get('/')
        request.META['HTTP_AUTHORIZATION'] = f'Bearer {self.valid_token}'

        user, _ = self.auth.authenticate(request)

        self.assertNotEqual(user, self.user)
        self.assertEqual(user.auth0_id, 'auth0|87654321')
        self.assertEqual(user.username, new_user_info['nickname'])
        self.assertEqual(user.email, new_user_info['email'])
        self.assertEqual(user.first_name, new_user_info['given_name'])
        self.assertEqual(user.last_name, new_user_info['family_name'])

        mock_update_user_info.assert_called_once()

    def test_authenticate_no_auth_header(self):
        """
        Test authentication without an authorization header.
        """
        request = self.factory.get('/')

        result = self.auth.authenticate(request)

        self.assertIsNone(result)

    def test_authenticate_invalid_auth_header_format(self):
        """
        Test authentication with an invalid authorization header format.
        """
        request = self.factory.get('/')
        request.META['HTTP_AUTHORIZATION'] = 'InvalidBearer token'

        result = self.auth.authenticate(request)

        self.assertIsNone(result)

    def test_authenticate_missing_token(self):
        """
        Test authentication with a missing token.
        """
        request = self.factory.get('/')
        request.META['HTTP_AUTHORIZATION'] = 'Bearer'

        result = self.auth.authenticate(request)

        self.assertIsNone(result)


if __name__ == '__main__':
    unittest.main()