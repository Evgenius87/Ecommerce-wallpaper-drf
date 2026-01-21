from django.test import tag
from rest_framework.test import APITestCase

from api.v1.mailing.serializers.mailing_serializer import MailingSerializer
from api.v1.mailing.factories.mailing_factory import MailingFactory


class MailingSerializerTest(APITestCase):

    """
    Unit tests for the MailingSerializer using Django REST Framework's APITestCase.
    These tests ensure that the serializer correctly validates email fields and
    handles valid, invalid, and missing email scenarios.
    """
    def setUp(self):
        """
        Set up test data using MailingFactory. This method runs before each test
        and provides a valid email for testing.
        """
        # Set up factory for generating fake mailing data
        self.factory = MailingFactory()

    @tag("mailing", "serializers")
    def test_valid_email(self):
        """
        Test that the serializer correctly validates a valid email.
        """
        valid_data = self.factory
        serializer = MailingSerializer(data=valid_data)

        # Assert the serializer is valid and the email is correctly processed
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['email'], valid_data['email'])

    @tag("mailing", "serializers")
    def test_invalid_email_format(self):
        """
        Test that the serializer raises an error for an invalid email format.
        """
        invalid_data = {'email': 'invalid-email'}
        serializer = MailingSerializer(data=invalid_data)

        # Assert that the serializer is invalid and raises an error
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)

    @tag("mailing", "serializers")
    def test_missing_email(self):
        """
        Test that the serializer raises an error if the email field is missing.
        """
        invalid_data = {}
        serializer = MailingSerializer(data=invalid_data)

        # Assert that the serializer is invalid due to missing email
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)
        self.assertEqual(serializer.errors['email'][0], "This field is required.")


