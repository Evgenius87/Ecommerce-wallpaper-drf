"""Views for the PromoCode module in the ArtDealer project.

This module provides API views for applying promotional codes to product orders, 
validating promo codes, and calculating the discounted price.

Views:
    - PromoCodeView: Handles promo code validation and discount application.

Example Usage:
    # Apply a promo code via API
    POST /api/v1/promocodes/
    {
        "promo_code": "DISCOUNT10",
        "price": 100.00
    }

    Response:
    {
        "price_with_promo": 90.00
    }
"""
from rest_framework import generics, status
from rest_framework import permissions
from rest_framework.response import Response
from django.utils.translation import gettext as _
from drf_spectacular.utils import extend_schema, OpenApiExample

from api.v1.promocodes.models import PromoCode
from api.v1.promocodes.services.promocode_services import (validate_promo, 
                                                           calculate_discount, 
                                                           get_promo_code)
from api.v1.promocodes.serializers.promocode_serializers import PromoCodeSerializer

@extend_schema(
    examples=[
        OpenApiExample(
            "Valid Promo Code Example",
            summary="Example of a valid promo code request",
            description="Example request body with a valid promo code and price",
            value={
                "promo_code": "DISCOUNT1",
                "price": 100.00,
                "price_with_discount": 90.00,
            },
            request_only=True,
        ),
        OpenApiExample(
            "Valid Promo Code Response",
            summary="Example of a successful response",
            description="Response containing the new discounted price",
            value={
                "price_with_promo": 90.00,
                "promo code": "DISCOUNT1"
            },
            response_only=True,
        ),
    ]
)
class PromoCodeView(generics.GenericAPIView):
    """API view for validating and applying promo codes to an order price.

    Attributes:
        serializer_class (Serializer): Serializer for promo code validation.
        permission_classes (list): Permissions required to access the view.
    """

    serializer_class = PromoCodeSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        """Apply a promo code to calculate the discounted price.

        Args:
            request (Request): The incoming request with promo code, price data and is_delete.

        Raises:
            ValidationError: If the promo code does not exist or is invalid.

        Returns:
            Response: A response containing the discounted price.
        """
        promo_code = request.data.get("promo_code", None)
        price = float(request.data.get("price", 0))
        price_with_discount = float(request.data.get("price_with_discount", 0))
        user = request.user

        promo_code_obj: PromoCode = get_promo_code(promo_code=promo_code)
        validate = validate_promo(promo_code_obj, user, price)

        if promo_code_obj.is_discount_price:
            price = calculate_discount(promo_code_obj=promo_code_obj, price=price_with_discount)
        else:
            price = calculate_discount(promo_code_obj=promo_code_obj, price=price)
        
        return Response([{"price_with_promo": price, "promo_code": promo_code}, _( "Promo code applied successfully.")], status=status.HTTP_200_OK)
