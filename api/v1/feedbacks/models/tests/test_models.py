from django.core.exceptions import ValidationError
from django.test import TestCase, tag
from api.v1.feedbacks.models.models import MessengerChoices, ServiceChoices, FeedbackEntry
from api.v1.feedbacks.factories.feedbacks_factory import FeedbackFactory
from api.v1.images.factories.image_factories import ImageFactory
from api.v1.images.models.models import Images
import uuid
from unittest.mock import Mock


class FeedbackEntryModelTest(TestCase):
    """
    Test case for the `FeedbackEntry` model.

    This test class is designed to validate the functionality and integrity of the
    `FeedbackEntry` model, ensuring that all aspects of the model's behavior conform
    to expectations. It includes tests for model creation, validation, and string
    representation. The tests cover the following functionalities:

    1. Creation of feedback entries using valid data.
    2. Validation of service and messenger choice labels.
    3. Verification of Meta class attributes.
    4. Phone number and resource link validation.
    5. File size and extension validation for uploaded images.
    6. Validation of the __str__ method for different feedback scenarios.
    7. Validation of message length constraints.
    """

    @tag("feedbacks", "models")
    def test_create_feedback_entry_valid(self):
        """Test creating a FeedbackEntry using the factory with valid data.

        This test ensures that a feedback entry can be successfully created using
        the FeedbackFactory and that it is correctly saved in the database.
        It verifies that the created instance is of the correct type and that it
        has a primary key assigned.
        """
        feedback = FeedbackFactory()
        self.assertIsInstance(feedback, FeedbackEntry)
        self.assertTrue(feedback.pk)

    @tag("feedbacks", "models")
    def test_service_choices(self):
        """Test the labels of ServiceChoices.

        This test checks the labels defined in the ServiceChoices enum to ensure
        that they correspond to the expected strings. This ensures that the labels
        are user-friendly and correctly represent the services offered.
        """
        self.assertEqual(ServiceChoices.WALLPAPER_PRINTING.label, "Printing wallpapers")
        self.assertEqual(ServiceChoices.WALLPAPER_PASTING.label, "Pasting wallpaper")
        self.assertEqual(
            ServiceChoices.WALLPAPER_FULL.label, 'Photo Wallpapers "turnkey"'
        )

    @tag("feedbacks", "models")
    def test_messenger_choices(self):
        """Test the labels of MessengerChoices.

        This test verifies that the labels defined in the MessengerChoices enum
        match the expected user-friendly strings. It ensures that the available
        messenger options are correctly represented.
        """
        self.assertEqual(MessengerChoices.TELEGRAM.label, "Telegram")
        self.assertEqual(MessengerChoices.MESSENGER.label, "Messenger")

    @tag("feedbacks", "models")
    def test_meta_class(self):
        """Test the Meta class attributes of FeedbackEntry.

        This test checks the attributes of the Meta class for the FeedbackEntry
        model, ensuring that they are set correctly for both singular and plural
        naming, as well as the default ordering of feedback entries based on
        the `created_at` field.
        """
        meta = FeedbackEntry._meta
        self.assertEqual(meta.verbose_name, "Feedback Entry")
        self.assertEqual(meta.verbose_name_plural, "Feedback Entries")
        self.assertEqual(meta.ordering, ["-created_at"])


    @tag("feedbacks", "models")
    def test_resource_link_validation_invalid(self):
        """Test resource_link validation with an invalid URL.

        This test verifies that providing an invalid URL for the resource_link
        field raises a ValidationError when full_clean is called. It checks
        that the model correctly validates the format of the URL.
        """
        feedback = FeedbackFactory.build(resource_link="invalid_link")
        with self.assertRaises(ValidationError):
            feedback.full_clean()

    @tag("feedbacks", "models")
    def test_file_size_validation_too_large(self):
        """Test file size validation with a file larger than 10MB.

        This test checks that the FeedbackEntry model raises a ValidationError
        when an uploaded image exceeds the maximum allowed file size of 10MB.
        It ensures that the file size validation logic is correctly implemented.
        """
        image = Images.objects.create(
            name="test_image",
            url="http://example.com/test_image.jpg",
            size=11 * 1024 * 1024
        )

        feedback = FeedbackEntry(uploaded_image=image)

        with self.assertRaises(ValidationError):
            feedback.full_clean()

    @tag("feedbacks", "models")
    def test_invalid_image_extension(self):
        """Test that an image with an invalid extension (GIF) raises a ValidationError."""

        invalid_image_name = f"test_{uuid.uuid4()}.gif"
        invalid_image_url = f"http://example.com/{invalid_image_name}"

        mock_image = Mock()
        mock_image.name = invalid_image_name
        mock_image.url = invalid_image_url

        image = Images(name=invalid_image_name, url=mock_image.url)

        feedback = FeedbackEntry(uploaded_image=image)

        with self.assertRaises(ValidationError):
            feedback.full_clean()

    @tag("feedbacks", "models")
    def test_uploaded_image_validation_valid(self):
        """Test valid image upload.

        This test checks that a valid image file can be uploaded successfully
        without raising any validation errors. It ensures that the uploaded
        image field is populated correctly after calling full_clean and save.
        """
        unique_image_name = f"test_image_{uuid.uuid4()}"
        image = ImageFactory.create(name=unique_image_name)
        feedback = FeedbackFactory.create(uploaded_image=image)

        self.assertTrue(feedback.uploaded_image)

    @tag("feedbacks", "models")
    def test_str_method_with_name(self):
        """Test the __str__ method with a name.

        This test verifies the string representation of a FeedbackEntry instance
        that has a name provided. It ensures that the __str__ method formats
        the output correctly, including the name and phone number.
        """
        feedback = FeedbackFactory(name="Test User", phone="+12345678901")
        self.assertEqual(str(feedback), "Test User – +12345678901")

    @tag("feedbacks", "models")
    def test_str_method_without_name(self):
        """Test the __str__ method without a name.

        This test checks the string representation of a FeedbackEntry instance
        when no name is provided. It ensures that the __str__ method defaults
        to 'Anonymous' for the name while including the phone number.
        """
        feedback = FeedbackFactory(name=None, phone="+12345678901")
        self.assertEqual(str(feedback), "Anonymous – +12345678901")

    @tag("feedbacks", "models")
    def test_message_validation_invalid(self):
        """Test message validation with a message longer than 500 characters.

        This test ensures that a message exceeding the character limit of 500
        raises a ValidationError when full_clean is called. It checks the
        enforcement of message length constraints in the FeedbackEntry model.
        """
        feedback = FeedbackFactory.build(message="A" * 501)
        with self.assertRaises(ValidationError):
            feedback.full_clean()
