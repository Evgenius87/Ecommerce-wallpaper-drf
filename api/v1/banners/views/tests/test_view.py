from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from api.v1.banners.models.models import Banners
from api.v1.images.models.models import Images
from api.v1.banners.factories.banners_factory import BannerFactory


class BannerTestCase(APITestCase):
    """
    Test case for the Banner API endpoints.

    Includes tests for listing banners and retrieving a single banner.
    """

    def test_get_banners_list_successful(self):
        """
        Test that a GET request to the banners list API returns only active banners.
        """
        active_image = Images.objects.create(
            name="active_banner",
            url="https://example.com/active_banner.jpg"
        )
        
        inactive_image = Images.objects.create(
            name="inactive_banner",
            url="https://example.com/inactive_banner.jpg"
        )

        active_banner = BannerFactory(is_active=True, image=active_image)
        inactive_banner = BannerFactory(is_active=False, image=inactive_image)

        url = reverse("banners")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], active_banner.title)

        banner_titles = [banner["title"] for banner in response.data]
        self.assertNotIn(inactive_banner.title, banner_titles)

        self.assertEqual(Banners.objects.count(), 2)

    def test_get_banner_by_id(self):
        """
        Test GET /banners/<id>/ returns correct banner data.
        """
        banner = BannerFactory()

        url = reverse("banner-detail", kwargs={"pk": banner.id}) 
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], banner.title)

    def test_get_nonexistent_banner(self):
        """
        Test GET /banners/<id>/ returns 404 for a non-existent banner.
        """
        url = reverse("banner-detail", kwargs={"pk": 999}) 
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
