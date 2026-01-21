from django.urls import reverse
from django.test import tag
from rest_framework import status
from rest_framework.test import APITestCase

from api.v1.textures.models.models import Varnish
from api.v1.textures.serializers.texture_serializers import TextureSerializer, VarnishSerializer
from api.v1.textures.factories.glue_price_factory import GluePriceFactory
from api.v1.textures.factories.textures_factory import TextureFactory
from api.v1.textures.factories.varnishes_factory import VarnishFactory
from api.v1.textures.models.models import Textures


class TexturesTests(APITestCase):

    def setUp(self) -> None:
        self.varnish_price = VarnishFactory()

    @tag("textures", "serializers")
    def test_check_correct_calculation(self):
        self.texture = TextureFactory(
            standard_price=100.00,
            premium_price=200.00,
            standard_price_with_discount=150.00,
            premium_price_with_discount=50.00,
        )
        self.glue_price = GluePriceFactory(area_from=0, area_to=10, price=10.00)
        url = reverse("texture_price", kwargs={"id": self.texture.id})
        response = self.client.get(
            url,
            data={
                "area": "10",
                "is_premium": "true",
                "is_varnish": "true",
                "is_glue": "true",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Textures.objects.count(), 1)
        self.assertEqual(response.data["texture_price"], "3010.00")
        self.assertEqual(response.data["texture_price_with_discount"], "1510.00")
        self.assertEqual(response.data["discount"], "1500.00")

    @tag("textures", "serializers")
    def test_get_texture_price_unsuccessful_wrong_data_type(self):
        self.texture = TextureFactory()
        url = reverse("texture_price", kwargs={"id": self.texture.id})
        response = self.client.get(
            url,
            data={
                "area": "area",
                "is_premium": "false",
                "is_varnish": "true",
                "is_glue": "true",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Textures.objects.count(), 1)

    @tag("textures", "serializers")
    def test_glue_price_not_found(self):
        """
        Test the case where glue price is not found for the given area.
        This should raise a validation error.
        """
        self.texture = TextureFactory(
            standard_price=10.00,
            premium_price=20.00,
            standard_price_with_discount=8.00,
            premium_price_with_discount=18.00,
        )
        url = reverse("texture_price", kwargs={"id": self.texture.id})
        response = self.client.get(
            url,
            data={
                "area": "100",  # Area that doesn't match any GluePriceFactory range
                "is_premium": "false",
                "is_varnish": "true",
                "is_glue": "true",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Glue price not found for the given area.", str(response.data))

    @tag("textures", "serializers")
    def test_check_calculation_without_glue(self):
        self.texture = TextureFactory(
            standard_price=100.00,
            premium_price=200.00,
            standard_price_with_discount=150.00,
            premium_price_with_discount=50.00,
        )
        self.glue_price = GluePriceFactory(area_from=0, area_to=10, price=10.00)
        url = reverse("texture_price", kwargs={"id": self.texture.id})
        response = self.client.get(
            url,
            data={
                "area": "10",
                "is_premium": "false",
                "is_varnish": "true",
                "is_glue": "false",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["texture_price"], "2000.00")
        self.assertEqual(response.data["texture_price_with_discount"], "2500.00")
        self.assertEqual(response.data["discount"], "-500.00")


class TextureSerializerTestCase(APITestCase):
    def setUp(self):
        self.texture = TextureFactory(is_varnish_coating=True)
        self.varnish = VarnishFactory()

    def test_texture_serializer_fields(self):
        serializer = TextureSerializer(instance=self.texture)
        data = serializer.data

        expected_fields = {
            "id", "name", "slug", "image", "description", "is_varnish_coating",
            "standard_price", "premium_price", "standard_price_with_discount",
            "premium_price_with_discount", "varnish"
        }
        self.assertEqual(set(data.keys()), expected_fields)

    def test_texture_serializer_with_varnish(self):
        serializer = TextureSerializer(instance=self.texture)
        data = serializer.data

        self.assertIsNotNone(data["varnish"])
        self.assertEqual(data["varnish"], VarnishSerializer(self.varnish).data)

    def test_texture_serializer_without_varnish(self):
        texture_without_varnish = TextureFactory(is_varnish_coating=False)
        serializer = TextureSerializer(instance=texture_without_varnish)
        data = serializer.data

        self.assertIsNone(data["varnish"])

    def test_texture_serializer_varnish_none_when_no_varnish(self):
        Varnish.objects.all().delete()
        texture = TextureFactory(is_varnish_coating=True)
        serializer = TextureSerializer(instance=texture)
        data = serializer.data

        self.assertIsNone(data["varnish"])


