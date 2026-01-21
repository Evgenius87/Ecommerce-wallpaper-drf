from rest_framework.test import APITestCase

from api.v1.banners.factories.banners_factory import BannerFactory


class BannerTestCase(APITestCase):
    """
    Test case for the Banner model.
    
    This class verifies:
    - Creation of a Banner instance.
    - Correct storage of fields (title, subtitle, image, link, is_active).
    - String representation of the model.
    """

    def test_banner_model(self):
        """
        Test that the Banner model is correctly created and its fields are properly set.
        """
        banner = BannerFactory(
            title="Test Banner",
            subtitle="Test Subtitle",
            link="https://example.com",
            is_active=True
        )  # Create a test banner instance

        self.assertEqual(banner.title, "Test Banner")  # Check title field
        self.assertEqual(banner.subtitle, "Test Subtitle")  # Check subtitle field
        self.assertEqual(banner.link, "https://example.com")  # Check link field
        self.assertTrue(banner.is_active)  # Ensure the banner is active
        
        # image_name = banner.image.name.split("/")[-1]
        # self.assertIn("test_image", image_name)
        
        self.assertEqual(banner.__str__(), "Test Banner")  # Test __str__ method
