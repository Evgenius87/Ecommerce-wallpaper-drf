"""
Tests for the PromoCodeSerializer.

This module provides test cases to validate the behavior of the PromoCodeSerializer,
ensuring proper handling of input data and field validations.

Classes:
    PromoCodeSerializerAPITestCase: Test case class for validating the PromoCodeSerializer.

Constants:
    NEW_PROMO_CODE (str): A sample promo code used for testing.
    PRICE (Decimal): A sample price used for testing.

Test Methods:
    - test_serializer_promo_code_field: Validates that the serializer correctly handles
      the promo_code field and input data.
"""
from decimal import Decimal
from django.test import tag
from rest_framework.test import APITestCase

from api.v1.promocodes.serializers.promocode_serializers import PromoCodeSerializer


class PromoCodeSerializerAPITestCase(APITestCase):
    """
    Test case class for validating the PromoCodeSerializer.

    This class tests that the serializer correctly validates and processes input data,
    particularly for the promo_code and price fields.
    """

    NEW_PROMO_CODE = "NEW_PROMO"
    PRICE = Decimal("20.00")
    PRICE_WITH_DISCOUNT = Decimal("100.00")
    IS_DELETE = (True, False)

    @tag("promocodes", "serializers")
    def test_serializer_promo_code_field(self):
        """
        Test that the serializer correctly validates the promo_code field.

        This test verifies that:
        - The serializer accepts valid input data.
        - The promo_code field is correctly extracted from the validated data.

        Assertions:
            - The serializer should be valid when provided with correct data.
            - The promo_code field in the validated data should match the input value.
        """
        data = {"promo_code": self.NEW_PROMO_CODE, 
                "price": self.PRICE, 
                "price_with_discount": self.PRICE_WITH_DISCOUNT, 
                "is_delete": self.IS_DELETE[0]
        }
        
        serializer = PromoCodeSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data["promo_code"], self.NEW_PROMO_CODE)
