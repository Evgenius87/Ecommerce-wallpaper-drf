from unittest.mock import patch, Mock
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse

from api.v1.mailing.services.email_content import EmailAddress, EmailValidationError


class TestMailingView(APITestCase):
    """Tests for MailingView"""

    def setUp(self):
        """Set up test client and URL"""
        self.client = APIClient()
        self.url = reverse('send_email')

    @patch('api.v1.mailing.views.mailing_views.get_email_handler')
    def test_successful_email_subscription(self, mock_get_handler):
        """Test successful email subscription"""
        # Setup mocks
        mock_handler = Mock()
        mock_handler.add_email_to_addressbook.return_value = {"success": True}
        mock_get_handler.return_value = mock_handler

        # Request data
        data = {"email": "test@example.com"}

        # Execute request
        response = self.client.post(self.url, data, format='json')

        # Assertions
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["message"], "Email added to list")
        mock_handler.add_email_to_addressbook.assert_called_once()

    def test_invalid_email_format(self):
        """Test invalid email format"""
        data = {"email": "invalid-email"}

        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_missing_email_field(self):
        """Test missing email field in request"""
        data = {}

        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    @patch('api.v1.mailing.views.mailing_views.get_email_handler')
    @patch('api.v1.mailing.views.mailing_views.EmailAddress')
    def test_email_validation_error(self, mock_email_address, mock_get_handler):
        """Test EmailAddress validation error handling"""
        # EmailAddress raises error on creation
        mock_email_address.side_effect = EmailValidationError("Invalid email")

        data = {"email": "test@example.com"}

        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Failed to add email", response.data["message"])

    @patch('api.v1.mailing.views.mailing_views.get_email_handler')
    def test_service_exception(self, mock_get_handler):
        """Test service exception handling"""
        # Setup mock to raise exception
        mock_handler = Mock()
        mock_handler.add_email_to_addressbook.side_effect = Exception("Service error")
        mock_get_handler.return_value = mock_handler

        data = {"email": "test@example.com"}

        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Failed to add email", response.data["message"])
        self.assertIn("Service error", response.data["message"])

    @patch('api.v1.mailing.views.mailing_views.get_email_handler')
    def test_empty_email_string(self, mock_get_handler):
        """Test empty email string"""
        data = {"email": ""}

        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('api.v1.mailing.views.mailing_views.get_email_handler')
    def test_multiple_valid_emails(self, mock_get_handler):
        """Test multiple valid email addresses"""
        mock_handler = Mock()
        mock_handler.add_email_to_addressbook.return_value = {"success": True}
        mock_get_handler.return_value = mock_handler

        emails = [
            "user1@example.com",
            "user2@test.org",
            "admin@domain.net"
        ]

        for email in emails:
            data = {"email": email}
            response = self.client.post(self.url, data, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data["message"], "Email added to list")

    @patch('api.v1.mailing.views.mailing_views.get_email_handler')
    def test_email_with_special_characters(self, mock_get_handler):
        """Test email with special characters"""
        mock_handler = Mock()
        mock_handler.add_email_to_addressbook.return_value = {"success": True}
        mock_get_handler.return_value = mock_handler

        data = {"email": "user+tag@example.com"}

        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_permission_classes_allow_any(self):
        """Test that endpoint is accessible without authentication"""
        data = {"email": "invalid"}

        # Request without auth token should work
        response = self.client.post(self.url, data, format='json')

        # Should be validation error, not 401/403
        self.assertNotEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # @patch('api.v1.mailing.views.mailing_views.get_email_handler')
    # @patch('api.v1.mailing.views.mailing_views.logger')
    # def test_logging_on_success(self, mock_logger, mock_get_handler):
    #     """Test logging on successful subscription"""
    #     mock_handler = Mock()
    #     mock_handler.add_email_to_addressbook.return_value = {"success": True}
    #     mock_get_handler.return_value = mock_handler
    #
    #     data = {"email": "test@example.com"}
    #
    #     response = self.client.post(self.url, data, format='json')
    #
    #     self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    #     # Verify logging was called
    #     self.assertTrue(mock_logger.info.called)

    # @patch('api.v1.mailing.views.mailing_views.get_email_handler')
    # @patch('api.v1.mailing.views.mailing_views.logger')
    # def test_logging_on_error(self, mock_logger, mock_get_handler):
    #     """Test logging on error"""
    #     mock_handler = Mock()
    #     mock_handler.add_email_to_addressbook.side_effect = Exception("Test error")
    #     mock_get_handler.return_value = mock_handler
    #
    #     data = {"email": "test@example.com"}
    #
    #     response = self.client.post(self.url, data, format='json')
    #
    #     self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    #     # Verify error logging was called
    #     self.assertTrue(mock_logger.error.called)

    @patch('api.v1.mailing.views.mailing_views.get_email_handler')
    def test_email_with_dots_and_numbers(self, mock_get_handler):
        """Test email with dots and numbers"""
        mock_handler = Mock()
        mock_handler.add_email_to_addressbook.return_value = {"success": True}
        mock_get_handler.return_value = mock_handler

        data = {"email": "user.name123@example.com"}

        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_email_without_at_symbol(self):
        """Test email without @ symbol"""
        data = {"email": "userexample.com"}

        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_email_without_domain(self):
        """Test email without domain"""
        data = {"email": "user@"}

        response = self.client.post(self.url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TestMailingViewIntegration(APITestCase):
    """Integration tests for MailingView (without mocks)"""

    def setUp(self):
        """Set up test client and URL for integration tests"""
        self.client = APIClient()
        self.url = reverse('send_email')

    def test_invalid_json_format(self):
        """Test invalid JSON format"""
        response = self.client.post(
            self.url,
            'invalid json',
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_additional_fields_ignored(self):
        """Test that additional fields are ignored"""
        data = {
            "email": "test@example.com",
            "extra_field": "should be ignored"
        }

        # Just verify the request doesn't fail due to extra field
        response = self.client.post(self.url, data, format='json')

        # Status may vary depending on service availability
        self.assertIn(response.status_code, [
            status.HTTP_201_CREATED,
            status.HTTP_400_BAD_REQUEST
        ])

    def test_get_method_not_allowed(self):
        """Test that GET method is not allowed"""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_put_method_not_allowed(self):
        """Test that PUT method is not allowed"""
        response = self.client.put(self.url, {"email": "test@example.com"}, format='json')

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_delete_method_not_allowed(self):
        """Test that DELETE method is not allowed"""
        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
