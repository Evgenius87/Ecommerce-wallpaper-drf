from django.test import tag
from rest_framework.test import APITestCase

from api.v1.textures.factories.glue_price_factory import GluePriceFactory


# class GluePriceTestCase(APITestCase):
#     @tag("textures", "models")
#     def test_glue_price_model(self):
#         self.glue_price = GluePriceFactory()
#         self.assertEqual(self.glue_price.area_from, 0)
#         self.assertEqual(self.glue_price.area_to, 10)
#         self.assertEqual(self.glue_price.price, 10.00)
#         self.assertEqual(self.glue_price.__str__(), "1: from 0 to 10 m2 - 10.0")
