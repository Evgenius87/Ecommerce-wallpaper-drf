import os
from rest_framework.test import APITestCase
from django.test import tag

from api.v1.banners.factories.banners_factory import BannerFactory
from api.v1.banners.serializers.banners_serializers import BannerSerializer
from api.v1.images.factories.image_factories import ImageFactory

class BannerSerializerTestCase(APITestCase):
    """
    Test case for the BannerSerializer.

    This class contains tests to validate that the serializer can successfully
    convert Banner model instances to and from JSON.
    """

    @tag("banners", "serializers")
    def test_banner_serializer_successful(self):
        """
        Test that the serializer correctly serializes a Banner instance.
        """
        banner = BannerFactory(title="Test Banner", link="https://example.com")
        serializer = BannerSerializer(instance=banner)
        data = serializer.data

        self.assertEqual(data["title"], "Test Banner")
        self.assertEqual(data["link"], "https://example.com")
        self.assertIn("image", data)

    @tag("banners", "serializers")
    def test_banner_serializer_unsuccessful_title(self):
        """
        Test that the serializer rejects invalid data, such as an incorrect type for the title field.
        """
        test_image = ImageFactory()

        invalid_titles = ["", "   "]
        for invalid_title in invalid_titles:
            banner_data = {
                "title": invalid_title,
                "link": "https://example.com",
                "image": test_image
            }
            serializer = BannerSerializer(data=banner_data)
            is_valid = serializer.is_valid()

            self.assertFalse(
                is_valid,
                msg=f"Expected validation to fail for title={repr(invalid_title)}. Errors: {serializer.errors}"
            )
            self.assertIn("title", serializer.errors)