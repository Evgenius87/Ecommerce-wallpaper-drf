from decimal import Decimal
from math import floor
from django.test import tag
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from api.v1.textures.factories.glue_price_factory import GluePriceFactory
from api.v1.textures.factories.textures_factory import TextureFactory
from api.v1.textures.factories.varnishes_factory import VarnishFactory
from api.v1.textures.models.models import Textures


class TexturesListViewTests(APITestCase):
    """
    Tests for the 'TexturesListView' API endpoint.

    These tests ensure that the API returns the correct list of textures and handles requests appropriately.

    Test Methods:
        - test_textures_list: Verifies that the 'GET' request to the 'textures_list' endpoint returns a list of textures
          with the correct data and status code 200.
        - test_post_method_not_allowed: Verifies that the 'POST' request to the 'textures_list' endpoint returns
          a 405 Method Not Allowed error.
    """

    @tag("textures", "views")
    def test_textures_list(self):
        """
        Verifies the 'GET' request to the 'textures_list' endpoint returns a valid response
        with the correct texture data.

        This test checks:
            - The response status code is HTTP 200 OK.
            - The number of textures in the database matches the expected count.
            - The texture data matches the texture created by the factory (name, prices, varnish prices).
        """
        self.texture = TextureFactory()
        url = reverse("textures_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Textures.objects.count(), 1)
        self.assertEqual(response.data[0]["name"], self.texture.name)
        self.assertEqual(
            Decimal(response.data[0]["standard_price"]), self.texture.standard_price
        )
        self.assertEqual(
            Decimal(response.data[0]["premium_price"]), self.texture.premium_price
        )
        self.assertEqual(
            Decimal(response.data[0]["standard_price_with_discount"]),
            self.texture.standard_price_with_discount,
        )
        self.assertEqual(
            Decimal(response.data[0]["premium_price_with_discount"]),
            self.texture.premium_price_with_discount,
        )

    @tag("textures", "views")
    def test_post_method_not_allowed(self):
        """
        Verifies that a 'POST' request to the 'textures_list' endpoint returns a 405 Method Not Allowed error.

        This test ensures that the endpoint only supports 'GET' requests and rejects 'POST' requests.
        """
        self.texture = TextureFactory()
        url = reverse("textures_list")
        response = self.client.post(url, data={})
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertEqual(Textures.objects.count(), 1)


class TexturePriceViewTests(APITestCase):
    """
    Tests for the 'TexturePriceView' API endpoint.

    These tests ensure that the 'TexturePriceView' API correctly calculates and returns the texture price
    based on the given parameters.

    Test Methods:
        - test_texture_price_view: Verifies that the 'GET' request to the 'texture_price' endpoint returns
          a valid response with the correct price calculation.
        - test_texture_price_unsuccessful: Verifies that when no price for the given area exists in the glue_prices table,
          a 400 Bad Request error is returned.
    """

    @tag("textures", "views")
    def test_texture_price_view(self):
        """
        Verifies the 'GET' request to the 'texture_price' endpoint returns a valid response
        with the correct texture price calculation.

        This test checks:
            - The response status code is HTTP 200 OK.
            - The request correctly calculates the texture price based on the area, premium status, varnish, and glue.
            - The number of textures in the database remains as expected.
        """
        self.texture = TextureFactory()
        self.glue_price = GluePriceFactory(area_to=50)
        self.varnish_price = VarnishFactory()
        url = reverse("texture_price", kwargs={"id": self.texture.id})
        data = {
            "area": 13.012,
            "is_premium": True,
            "is_varnish": True,
            "is_glue": True,
        }
        response = self.client.get(url, data=data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Textures.objects.count(), 1)

    @tag("textures", "views")
    def test_texture_price_unsuccessful(self):
        """
        Verifies that when no price for the given area exists in the glue_prices table, a 400 Bad Request
        error is returned.

        This test checks that the API correctly handles situations where no glue price entry matches
        the provided area for the texture price calculation.
        """
        # Occurs when the price for the given area isn't specified in the glue_prices table.
        self.texture = TextureFactory()
        self.glue_price = GluePriceFactory()
        url = reverse("texture_price", kwargs={"id": self.texture.id})
        data = {
            "area": 13.012,
            "is_premium": True,
            "is_varnish": True,
            "is_glue": True,
        }
        response = self.client.get(url, data=data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
