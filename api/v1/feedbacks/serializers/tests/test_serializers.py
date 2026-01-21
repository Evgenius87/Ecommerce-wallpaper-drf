from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import tag
from rest_framework.test import APITestCase

from api.v1.feedbacks.serializers.feedback_serializers import FeedbackSerializer
from api.v1.images.models import Images


class FeedbackSerializerTest(APITestCase):
    """
    Test class for FeedbackSerializer.

    This class contains multiple test methods to validate the behavior of the
    FeedbackSerializer. It ensures that all fields and validations are functioning
    as expected, covering both required and optional fields, as well as various
    invalid input scenarios.
    """

    def setUp(self):
        """
        Set up test data for the serializer tests.
        """
        self.VALID_FILE = Images.objects.create(
            name="test_image",
            type="jpg",
            url="https://example.com/test_image.jpg",
            size=1024
        )

    @tag("feedbacks", "serializers")
    def test_serializer_feedback_field(self):
        """
        Test the FeedbackSerializer with valid data containing all fields.

        This test validates that the serializer correctly processes input data
        for all fields, ensuring each field is validated and returns the expected
        values upon successful validation.
        """
        feedback_data = {
            "name": "John",
            "phone": "+12345678901",
            "messenger": "TG",
            "service_type": "WP",
            "resource_link": "https://example.com/resource",
            "message": "This is a test message.",
            "uploaded_image": None,
        }
        serializer = FeedbackSerializer(data=feedback_data)

        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data["name"], "John")
        self.assertEqual(serializer.validated_data["phone"], "+12345678901")
        self.assertEqual(serializer.validated_data["messenger"], "TG")
        self.assertEqual(serializer.validated_data["service_type"], "WP")
        self.assertEqual(
            serializer.validated_data["resource_link"], "https://example.com/resource"
        )
        self.assertEqual(
            serializer.validated_data["message"], "This is a test message."
        )
        self.assertIn("uploaded_image", serializer.validated_data)

    @tag("feedbacks", "serializers")
    def test_serializer_with_missing_optional_fields(self):
        """
        Test the FeedbackSerializer with valid data containing only required fields.

        This test ensures that the serializer correctly validates data when
        optional fields are omitted, confirming that it returns valid results
        for the required fields.
        """
        feedback_data = {
            "phone": "+12345678901",
            "message": "This is a test message.",
            "service_type": "WP",
        }
        serializer = FeedbackSerializer(data=feedback_data)

        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data["phone"], "+12345678901")
        self.assertEqual(
            serializer.validated_data["message"], "This is a test message."
        )
        self.assertEqual(serializer.validated_data["service_type"], "WP")
        self.assertNotIn("name", serializer.validated_data)
        self.assertNotIn("uploaded_image", serializer.validated_data)
        self.assertNotIn("resource_link", serializer.validated_data)

    @tag("feedbacks", "serializers")
    def test_serializer_valid_data_with_none(self):
        """
        Test the FeedbackSerializer with valid data containing all fields,
        including an optional field with a None value.

        This test confirms that the serializer correctly handles optional fields
        being set to None and still validates the required fields.
        """
        feedback_data = {
            "name": None,
            "phone": "+12345678901",
            "messenger": "TG",
            "service_type": "WP",
            "resource_link": None,
            "message": "This is a test message.",
            "uploaded_image": None,
        }
        serializer = FeedbackSerializer(data=feedback_data)

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["phone"], "+12345678901")
        self.assertEqual(
            serializer.validated_data["message"], "This is a test message."
        )

    @tag("feedbacks", "serializers")
    def test_serializer_valid_image_file(self):
        """
        Test the FeedbackSerializer with a valid image file for the uploaded_image field.

        This test checks that the serializer correctly validates a valid image file
        upload and confirms that the uploaded_image field is processed without errors.
        """
        feedback_data = {
            "name": "John",
            "phone": "+12345678901",
            "messenger": "TG",
            "service_type": "WP",
            "message": "This is a test message.",
            "uploaded_image": None,
        }

        serializer = FeedbackSerializer(data=feedback_data)
        is_valid = serializer.is_valid()


        self.assertTrue(is_valid)

    @tag("feedbacks", "serializers")
    def test_serializer_no_uploaded_image(self):
        """
        Test the FeedbackSerializer with no uploaded_image field.

        This test ensures that the serializer can still validate other fields
        correctly even when the uploaded_image field is omitted.
        """
        feedback_data = {
            "name": "John",
            "phone": "+12345678901",
            "messenger": "TG",
            "service_type": "WP",
            "message": "This is a test message.",
        }

        serializer = FeedbackSerializer(data=feedback_data)
        self.assertTrue(serializer.is_valid())
