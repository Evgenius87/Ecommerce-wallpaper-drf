from django.urls import reverse
from django.test import tag
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase

from api.v1.interiors.models.models import Interiors
from api.v1.interiors.factories.interiors_factory import InteriorFactory


class InteriorTestCase(APITestCase):
    """
    Test case for the InteriorsListView.

    This class contains tests for the list view of Interiors, checking that:
    - A GET request returns the correct data.
    - A POST request is correctly disallowed.
    """

    @tag("interiors", "views")
    def test_get_interiors_list_successful(self):
        """
        Test that a GET request to the Interiors list API returns the correct response.
        """
        cache.clear()
        self.interior = InteriorFactory(
            image=None
        )  # Create a test interior with no image
        url = reverse("interiors_list")  # Call the API endpoint for listing interiors
        response = self.client.get(url)
        self.assertEqual(
            response.status_code, status.HTTP_200_OK
        )  # Check that the response is successful (200 OK)
        self.assertEqual(
            response.data[0]["name"], self.interior.name
        )  # Verify that the response data matches the created interior
        self.assertEqual(response.data[0]["image"], None)
        self.assertEqual(
            Interiors.objects.count(), 1
        )  # Check that the count of Interiors objects is 1

    @tag("interiors", "views")
    def test_post_method_not_allowed(self):
        """
        Test that a POST request to the Interiors list API is not allowed (405 error).
        """
        self.interior = InteriorFactory()
        url = reverse("interiors_list")
        response = self.client.post(
            url, data={}
        )  # Call the POST method on the interiors list endpoint (which should not be allowed)
        self.assertEqual(
            response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED
        )  # Check that POST method is not allowed (405 Method Not Allowed)
        self.assertEqual(
            Interiors.objects.count(), 1
        )  # Verify that the number of Interiors objects hasn't changed
