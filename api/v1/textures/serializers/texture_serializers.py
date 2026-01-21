from decimal import Decimal
from math import ceil

from rest_framework import serializers
from drf_spectacular.utils import extend_schema_serializer,OpenApiExample

from api.v1.textures.models.models import GluePrice, Textures, Varnish
from api.v1.textures.services.texture_service import TexturePriceCalculator
from api.v1.images.serializers.images_serializer import ImagesSerializer


@extend_schema_serializer(
    examples=[
        {
            "retail_price": "200.00",
            "discount_price": "150.00",
        }
    ]
)
class VarnishSerializer(serializers.ModelSerializer):
    """
        Serializer for Varnish model.
        This serializer provides retail and discount prices for varnish per square meter.
        Fields:
            retail_price (Decimal): The full price per square meter.
            discount_price (Decimal, optional): The discounted price per square meter.
        """
    class Meta:
        model = Varnish
        fields = ["retail_price", "discount_price"]


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            name="Texture example",
            description="Example of texture details including price and discount options.",
            value={
                "id": 1,
                "name": "Modern Texture",
                "slug": "modern-texture",
                "image": {
                            "id": 1,
                            "name": "my_photo",
                            "type": "png",
                            "url": "https://fyiuoxfid.supabase.co/storage/v1/object/public/ArtPet_bucket/90197332.png?",
                            "size": 776026,
                            "uploaded_at": "2025-04-01T13:26:07.537957+03:00",
                            "updated_at": "2025-04-01T13:26:07.537957+03:00"
                          },
                "is_varnish_coating": True,
                "description": "A modern texture suitable for premium interiors.",
                "standard_price": 100,
                "premium_price": 150,
                "standard_price_with_discount": 90,
                "premium_price_with_discount": 135,
                "varnish": {
                    "retai_price": 100,
                    "discount_price": 80,
                },
            },
            response_only=True,
        )
    ]
)
class TextureSerializer(serializers.ModelSerializer):
    """
    Serializer for converting texture model data into a JSON format.

    This serializer handles the conversion of `Textures` model instances into JSON
    format, including fields for both standard and premium prices, as well as
    their respective discounted prices. The serializer is used to represent
    texture data.

    Fields:
        standard_price (int): The regular price of the texture.
        premium_price (int): The price of the premium texture.
        standard_price_with_discount (int): The price of the standard texture with a discount.
        premium_price_with_discount (int): The price of the premium texture with a discount.
        varnish (obj): Consist of two fields: retail_price(str), discount_price(str).
    """

    varnish = serializers.SerializerMethodField()
    image = ImagesSerializer(read_only=True)

    class Meta:
        model = Textures
        fields = [
            "id", "name", "slug", "image", "description", "is_varnish_coating",
            "standard_price", "premium_price", "standard_price_with_discount",
            "premium_price_with_discount", "varnish"
        ]

    def get_varnish(self, obj):

        if obj.is_varnish_coating:
            varnish_data = Varnish.objects.first()
            if varnish_data:
                return VarnishSerializer(varnish_data).data
        return None


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            "Valid input",
            value={"area": "10.500", "is_premium": True, "is_varnish": False, "is_glue": True},
            description="Example of a valid input for texture price calculation.",
            request_only=True,
        ),
        OpenApiExample(
            "Glue price not found",
            value={"detail": "Glue price not found for the given area."},
            description="Error when no glue price is available for the specified area.",
            response_only=True,
        ),
    ]
)
class TexturePriceParamsSerializer(serializers.Serializer):
    """
    Serializer for validating and serializing the parameters used for calculating texture prices.

    This serializer ensures the data needed for price calculation is valid. It is
    used when receiving user input related to texture pricing, such as area size
    and product preferences (premium, varnish, glue).

    Fields:
        area (Decimal): The area of the texture to calculate the price for.
        is_premium (bool): Whether the user selected a premium texture.
        is_varnish (bool): Whether the user wants varnish applied to the texture.
        is_glue (bool): Whether glue is required for the texture.

    Methods:
        validate: check if there is a glue price for the given area if is_glue is True
    """

    area = serializers.DecimalField(max_digits=10, decimal_places=3, required=True)
    is_premium = serializers.BooleanField(required=True)
    is_varnish = serializers.BooleanField(required=True)
    is_glue = serializers.BooleanField(required=True)

    def validate(self, attrs):
        """
        Validates the serializer data.
        Ensures that if `is_glue` is True, there is a corresponding glue price
        available for the given area.
        Args:
            attrs (dict): The validated data.
        Raises:
            serializers.ValidationError: If no glue price is found for the given area.
        Returns:
            dict: The validated attributes.
        """
        if attrs["is_glue"]:
            glue_price = GluePrice.objects.filter(
                area_from__lte=attrs["area"], area_to__gte=attrs["area"]
            ).exists()
            if not glue_price:
                raise serializers.ValidationError({"Glue price not found for the given area."})
        return attrs


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            name="Texture Price Calculation Example",
            description="Example response for texture price calculation including discounts and glue price.",
            value={
                "texture_price": "120.00",
                "texture_price_with_discount": "108.00",
                "discount": "12.00"
            },
            response_only=True,
        )
    ]
)
class TexturePriceSerializer(serializers.ModelSerializer):
    """
    Serializer for retrieving texture price calculations.

    This serializer does not expose any direct fields from the `Textures` model.
    Instead, it computes texture prices dynamically based on query parameters
    provided in the request context.

    Attributes:
        Meta (class): Defines the model and read-only computed fields.

    Methods:
        to_representation(instance): Returns the calculated price values.
        get_serialized_query_params(): Extracts and validates query parameters from the request.
    """
    class Meta:
        model = Textures
        fields = []
        extra_kwargs = {
            "texture_price": {"read_only": True},
            "texture_price_with_discount": {"read_only": True},
            "discount": {"read_only": True},
        }

    def to_representation(self, instance):
        """
        Returns the computed price data for the given texture instance.

        This method extracts query parameters from the request, validates them,
        and then uses the `TexturePriceCalculator` to determine the prices.
        Args:
            instance (Textures): The texture instance.
        Returns:
            dict: A dictionary containing the calculated texture prices:
                - `texture_price`: The full price of the texture.
                - `texture_price_with_discount`: The price after applying a discount.
                - `discount`: The discount amount.
        """
        params = self.get_serialized_query_params()
        calculator = TexturePriceCalculator(instance, **params)

        return {
            "texture_price": f"{calculator.texture_price:.2f}",
            "texture_price_with_discount": f"{calculator.texture_price_with_discount:.2f}",
            "discount": f"{calculator.discount:.2f}",
        }

    def get_serialized_query_params(self):
        """
        Extracts and validates query parameters from the request context.

        The method retrieves the query parameters from the request,
        validates them using `TexturePriceParamsSerializer`, and returns the validated data.
        Returns:
            dict: A dictionary of validated parameters.
        Raises:
            serializers.ValidationError: If any query parameters are invalid.
        """
        query_params = self.context.get("request").query_params.dict()
        serialized_query_params = TexturePriceParamsSerializer(data=query_params)
        serialized_query_params.is_valid(raise_exception=True)
        return serialized_query_params.data

