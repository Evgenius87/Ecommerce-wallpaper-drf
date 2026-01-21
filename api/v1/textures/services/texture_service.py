from decimal import Decimal
from math import ceil
from api.v1.textures.models.models import GluePrice, Varnish


class TexturePriceCalculator:
    """
    A calculator for determining the total price of a texture, including optional varnish and glue costs.

    This class calculates the price based on texture type, area, premium status, varnish, and glue options.
    It supports applying discounts when available.

    Attributes:
        texture (Textures): The texture object for which the price is calculated.
        area (Decimal): The total area in square meters.
        is_premium (bool): Indicates whether the premium price should be applied.
        is_varnish (bool): Indicates whether varnish should be applied.
        is_glue (bool): Indicates whether glue should be applied.
        varnish_price (Decimal): The price of varnish per m² (if applicable).
        glue_price (Decimal): The price of glue based on area (if applicable).
        texture_price (int): The total price without discounts.
        texture_price_with_discount (int): The total price with discounts applied.
        discount (int): The total discount amount.

    Methods:
        get_texture_price_value(with_discount): Returns the texture price per m² based on premium status and discount.
        get_glue_price(): Retrieves the glue price based on the area range.
        get_varnish_price(): Retrieves the varnish price, using a discount price if available.
        calculate_price(with_discount): Computes the total price based on texture, varnish, and glue options.
    """
    def __init__(self, texture, area, is_premium, is_varnish, is_glue):
        """
        Initializes the TexturePriceCalculator with the provided parameters.
        Args:
            texture (Textures): The texture object.
            area (float or int): The total area in square meters.
            is_premium (bool): Whether to use the premium pricing.
            is_varnish (bool): Whether varnish is included in the pricing.
            is_glue (bool): Whether glue is included in the pricing.
        """
        self.texture = texture
        self.area = Decimal(area)
        self.is_premium = is_premium
        self.is_varnish = is_varnish
        self.is_glue = is_glue

        self.varnish_price = self.get_varnish_price() if self.is_varnish else 0
        self.glue_price = self.get_glue_price() if self.is_glue else 0

        self.texture_price = self.calculate_price()
        self.texture_price_with_discount = self.calculate_price(with_discount=True)
        self.discount = self.texture_price - self.texture_price_with_discount

    def get_texture_price_value(self, with_discount):
        """
        Retrieves the price per m² for the texture, considering premium and discount options.
        Args:
            with_discount (bool): Whether to apply a discount.
        Returns:
            Decimal: The price per m² of the texture.
        """
        if with_discount:
            return (
                self.texture.premium_price_with_discount
                if self.is_premium
                else self.texture.standard_price_with_discount
            )
        return self.texture.premium_price if self.is_premium else self.texture.standard_price

    def get_glue_price(self):
        """
        Retrieves the glue price based on the specified area.
        Returns:
            Decimal: The glue price for the given area.
        """
        glue_price = GluePrice.objects.filter(
            area_from__lte=self.area, area_to__gte=self.area
        ).first()
        return glue_price.price

    @staticmethod
    def get_varnish_price():
        """
        Retrieves the varnish price, preferring the discount price if available.
        Returns:
            Decimal: The varnish price per m².
        """
        varnish_data = Varnish.objects.first()
        if varnish_data.discount_price:
            return varnish_data.discount_price
        return varnish_data.retail_price

    def calculate_price(self, with_discount=False):
        """
        Computes the total price based on texture price, varnish price, and glue price.
        Args:
            with_discount (bool): Whether to apply the discount price.
        Returns:
            int: The final total price, rounded up.
        """
        texture_price = self.get_texture_price_value(with_discount)
        if not texture_price:
            texture_price = self.get_texture_price_value(with_discount=False)
        total_price = (self.area * texture_price) + (self.area * self.varnish_price) + self.glue_price
        return ceil(total_price)


