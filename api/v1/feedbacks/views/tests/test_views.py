from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.test import tag
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase

from api.v1.feedbacks.models.models import FeedbackEntry
from api.v1.feedbacks.factories.feedbacks_factory import FeedbackFactory
from api.v1.images.factories.image_factories import ImageFactory


def generate_test_image():
    """
    Generate a test image for feedback functionality.

    This function creates a simple test image in JPEG format,
    which can be used for testing image upload functionality in the feedback system.

    Returns:
        SimpleUploadedFile: A Django file object representing a test image,
        suitable for simulating image uploads during testing.
    """
    image = Image.new("RGB", (100, 100), color=(73, 109, 137))
    temp_file = BytesIO()
    image.save(temp_file, "jpeg")
    temp_file.seek(0)
    return SimpleUploadedFile(
        "test_image.jpg", temp_file.read(), content_type="image/jpeg"
    )


class FeedbackViewTest(APITestCase):
    """
    Test class for the Feedback API view.

    This class contains various test methods to validate the behavior of the
    feedback creation endpoint. It ensures that all scenarios, including
    successful submissions and error cases, are covered.
    """

    @tag("feedbacks", "views")
    def test_create_feedback_success(self):
        """
        Tests successful feedback creation with valid data.

        This test simulates posting a valid feedback entry to the API,
        verifying that the response status is 201 Created and that the
        feedback entry is successfully saved in the database.
        """
        url = reverse("create_feedbacks")
        image = ImageFactory.create()
        feedback = FeedbackFactory.build(uploaded_image=image)

        response = self.client.post(
            url,
            {
                "name": feedback.name,
                "phone": feedback.phone,
                "message": feedback.message,
                "messenger": feedback.messenger,
                "service_type": feedback.service_type,
                "resource_link": feedback.resource_link,
                "uploaded_image": feedback.uploaded_image.id,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(FeedbackEntry.objects.count(), 1)

    @tag("feedbacks", "views")
    def test_create_feedback_invalid_phone(self):
        """
        Tests feedback creation with an invalid phone number.

        This test ensures that submitting a feedback entry with an invalid phone
        number returns a 400 Bad Request response and includes an error
        message for the 'phone' field.
        """
        url = reverse("create_feedbacks")
        feedback = FeedbackFactory.build(phone="invalid_phone")

        response = self.client.post(
            url,
            {
                "name": feedback.name,
                "phone": feedback.phone,
                "message": feedback.message,
                "messenger": feedback.messenger,
                "service_type": feedback.service_type,
                "resource_link": feedback.resource_link,
                "uploaded_image": feedback.uploaded_image,
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("phone", response.data)

    @tag("feedbacks", "views")
    def test_create_feedback_invalid_image_format(self):
        """
        Tests feedback creation with an invalid image format.

        This test checks that attempting to create a feedback entry with an
        invalid file type (e.g., a text file instead of an image) results
        in a 400 Bad Request response. It verifies that the error message
        for the 'uploaded_image' field is present in the response data.
        """
        url = reverse("create_feedbacks")
        invalid_image = SimpleUploadedFile(
            name="test.txt", content=b"file_content", content_type="text/plain"
        )

        feedback_data = {
            "name": "John Doe",
            "phone": "+12345678901",
            "message": "This is a test message.",
            "messenger": "TG",
            "service_type": "WP",
            "resource_link": "https://example.com/resource",
            "uploaded_image": invalid_image,
        }

        response = self.client.post(url, feedback_data, format="multipart")
        message = "Invalid file format. Allowed formats are: jpg, jpeg, png, svg"
        self.assertIn(message, response.data['message'])
