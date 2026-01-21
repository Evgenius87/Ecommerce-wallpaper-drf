from decimal import Decimal

from rest_framework.test import APITestCase

from api.v1.textures.services.texture_service import TexturePriceCalculator
from api.v1.textures.factories.varnishes_factory import VarnishFactory
from api.v1.textures.factories.glue_price_factory import GluePriceFactory
from api.v1.textures.factories.textures_factory import TextureFactory


class TexturePriceCalculatorTestCace(APITestCase):

    def setUp(self) -> None:
        self.texture1 = TextureFactory(standard_price=100,
                                       premium_price=200,
                                       standard_price_with_discount=150,
                                       premium_price_with_discount=50)

        self.texture2 = TextureFactory(standard_price=100,
                                       premium_price=200,
                                       standard_price_with_discount=None,
                                       premium_price_with_discount=None)

        self. glue_price = GluePriceFactory()
        self.varnish_price = VarnishFactory()

        self.calculator1 = TexturePriceCalculator(
            texture=self.texture1,
            area=10,
            is_premium=True,
            is_varnish=True,
            is_glue=True
        )
        self.calculator2 = TexturePriceCalculator(
            texture=self.texture2,
            area=10,
            is_premium=False,
            is_varnish=False,
            is_glue=False
        )



    def test_calculate_successfull(self):

        texture_price = self.calculator1.texture_price
        texture_price_with_discount = self.calculator1.texture_price_with_discount
        discount = texture_price - texture_price_with_discount

        self.assertEqual(self.calculator1.texture_price, 3010)
        self.assertEqual(self.calculator1.texture_price_with_discount, 1510)
        self.assertEqual(self.calculator1.discount, discount)

        texture_price = self.calculator2.texture_price
        texture_price_with_discount = self.calculator2.texture_price_with_discount
        discount = texture_price - texture_price_with_discount

        self.assertEqual(self.calculator2.texture_price, 1000)
        self.assertEqual(self.calculator2.texture_price_with_discount, 1000)
        self.assertEqual(self.calculator2.discount, discount)

    def test_calculate_without_varnish_discount_price(self):

        self.varnish_price.discount_price = None
        self.varnish_price.save()
        self.calculator3 = TexturePriceCalculator(
            texture=self.texture1,
            area=10,
            is_premium=True,
            is_varnish=True,
            is_glue=True
        )

        texture_price = self.calculator3.texture_price
        texture_price_with_discount = self.calculator3.texture_price_with_discount
        discount = texture_price - texture_price_with_discount

        self.assertEqual(self.calculator3.texture_price, 4010)
        self.assertEqual(self.calculator3.texture_price_with_discount, 2510)
        self.assertEqual(self.calculator3.discount, discount)



