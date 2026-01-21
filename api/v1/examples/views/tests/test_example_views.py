from django.urls import reverse
from django.test import tag
from rest_framework import status
from rest_framework.test import APITestCase
from django.core.cache import cache

from api.v1.examples.models.models import Examples
from api.v1.examples.factories.example_factory import ExampleFactory


class ExampleTestCase(APITestCase):
    """
    Test case for the ExamplesListView.

    This class contains tests for the list view of Examples, checking that:
    - A GET request returns the correct data.
    """

    @tag("examples", "views")
    def test_get_interiors_list_successful(self):
        """
        Test that a GET request to the Examples list API returns the correct response.
        """
        cache.clear()
        self.example = ExampleFactory(
            image=None
        )  # Create a test interior with no image
        url = reverse("examples_list")  # Call the API endpoint for listing interiors
        response = self.client.get(url)
        self.assertEqual(
            response.status_code, status.HTTP_200_OK
        )  # Check that the response is successful (200 OK)
        self.assertEqual(
            response.data["result"][0]["name"], self.example.name
        )  # Verify that the response data matches the created interior
        self.assertEqual(response.data["result"][0]["image"], None)
        self.assertEqual(
            Examples.objects.count(), 1
        )  # Check that the count of Interiors objects is 1

    @tag("examples", "views")
    def test_post_method_not_allowed(self):
        """
        Test that a POST request to the Interiors list API is not allowed (405 error).
        """
        self.example = ExampleFactory()
        url = reverse("examples_list")
        response = self.client.post(
            url, data={}
        )  # Call the POST method on the interiors list endpoint (which should not be allowed)
        self.assertEqual(
            response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED
        )  # Check that POST method is not allowed (405 Method Not Allowed)
        self.assertEqual(
            Examples.objects.count(), 1
        )  # Verify that the number of Interiors objects hasn't changed

    def tearDown(self) -> None:
        Examples.objects.all().delete()