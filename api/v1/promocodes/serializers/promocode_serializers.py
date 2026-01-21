"""
Serializers for the PromoCode model.

This module defines serializers for the PromoCode model, enabling conversion
between model instances and data representations such as JSON. These serializers
are primarily used for API interactions.

Classes:
    PromoCodeSerializer: A serializer for the PromoCode model, including fields for
                         price and promo code.
"""
from rest_framework import serializers
from drf_spectacular.utils import extend_schema_serializer, OpenApiExample


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            "Valid Promo Code Example",
            summary="Example of applying a promo code",
            description="A valid promo code that applies a discount to a given price.",
            value={
                "price": 100.0,
                "price_with_discount": 90.0,
                "promo_code": "DISCOUNT10",
            },
            response_only=True
        )
    ]
)
class PromoCodeSerializer(serializers.Serializer):
    """
    Serializer for the PromoCode model.

    Attributes:
        price (DecimalField): A decimal field for the price of the promo code,
                              with up to 10 digits and 2 decimal places.

    Meta:
        model (PromoCode): Specifies the model to be serialized.
        fields (list): Specifies the fields to include in the serialized output
                       ("price" and "promo_code").
    """
    price = serializers.DecimalField(max_digits=10, decimal_places=2)
    price_with_discount = serializers.DecimalField(max_digits=10, decimal_places=2)
    promo_code = serializers.CharField()