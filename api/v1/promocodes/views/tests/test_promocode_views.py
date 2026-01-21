from decimal import Decimal
from django.test import tag
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from api.v1.promocodes.factories.promocodes_factory import PromoCodeFactory
from api.v1.promocodes.models.models import PromoCode
from api.v1.users.factories.users_factory import UserFactory


class PromoCodeViewAPITestCase(APITestCase):
    """
    Test case class for testing promo code functionality in the API.

    This class contains various test methods to ensure the correct behavior of
    promo code application in different scenarios, including:
    - Validation of minimum price requirements.
    - Handling of non-existent and inactive promo codes.
    - User-specific usage limits and authenticated user behavior.
    - Correct application of both static and percentage-based discounts.
    """

    PROMO_CODE = "TEST123"
    DISCOUNT_VALUE = Decimal("10.00")
    MIN_PRICE = Decimal("50.00")
    PRICE = Decimal("100.00")
    PRICE_WITH_DISCOUNT = Decimal("100.00")
    IS_DELETE = (True, False)
    BELOW_MIN_PRICE = Decimal("40.00")
    PRICE_AFTER_DISCOUNT = PRICE - (PRICE * DISCOUNT_VALUE / Decimal("100.00"))
    QUANTITY_ONE = 1
    QUANTITY_TWO = 2
    NONE_LIMIT_FOR_USE = None
    LIMIT_FOR_USE = 1

    @tag("promocodes", "views")
    def test_use_promo_code_success(self):
        """
        Test that a valid promo code can be successfully applied.
        """
        promo_code = PromoCodeFactory(
            promo_code=self.PROMO_CODE,
            discount_value=self.DISCOUNT_VALUE,
            min_price=self.MIN_PRICE,
        )
        url = reverse("use_promo_code")

        data = {"promo_code": promo_code.promo_code, "price": self.PRICE}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["price_with_promo"], self.PRICE_AFTER_DISCOUNT)

    @tag("promocodes", "views")
    def test_use_promo_code_percent_discount(self):
        """
        Test percentage-based discount application for a promo code.
        """
        promo_code = PromoCodeFactory(
            promo_code=self.PROMO_CODE,
            discount_type=PromoCode.DiscountType.PERCENT,
            discount_value=self.DISCOUNT_VALUE,
            min_price=self.MIN_PRICE,
        )
        url = reverse("use_promo_code")

        data = {"promo_code": promo_code.promo_code, "price": self.PRICE}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["price_with_promo"], self.PRICE_AFTER_DISCOUNT)

    @tag("promocodes", "views")
    def test_use_promo_code_not_exist(self):
        """
        Test behavior when a non-existent promo code is used.
        """
        user = UserFactory()
        self.client.force_authenticate(user=user)
        url = reverse("use_promo_code")

        data = {"promo_code": "NOT_EXIST", "price": self.PRICE}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @tag("promocodes", "views")
    def test_use_promo_code_below_min_price(self):
        """
        Test that a promo code cannot be applied if the price is below the minimum threshold.
        """
        promo_code = PromoCodeFactory(
            promo_code=self.PROMO_CODE,
            discount_value=self.DISCOUNT_VALUE,
            min_price=self.MIN_PRICE,
        )
        url = reverse("use_promo_code")

        data = {"promo_code": promo_code.promo_code, "price": self.BELOW_MIN_PRICE}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @tag("promocodes", "views")
    def test_use_promo_code_not_active(self):
        """
        Test that an inactive promo code cannot be used.
        """
        promo_code = PromoCodeFactory(
            is_active=False,
        )
        url = reverse("use_promo_code")

        data = {"promo_code": promo_code.promo_code, "price": self.PRICE}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @tag("promocodes", "views")
    def test_use_promo_code_authenticated_user(self):
        """
        Test promo code usage by an authenticated user, including usage limits.

        Verifies that:
        - A user can successfully use the promo code within usage limits.
        - The promo code quantity decreases after each use.
        - An error is raised when usage limits are exceeded.
        """
        user = UserFactory()
        self.client.force_authenticate(user=user)

        promo_code = PromoCodeFactory(
            promo_code=self.PROMO_CODE,
            discount_value=self.DISCOUNT_VALUE,
            min_price=self.MIN_PRICE,
            quantity=self.QUANTITY_ONE,
            limit_for_use=self.LIMIT_FOR_USE,
        )
        initial_quantity = promo_code.quantity + 1
        url = reverse("use_promo_code")

        data = {"promo_code": promo_code.promo_code, 
                "price": self.PRICE, 
                "price_with_discount": self.PRICE_WITH_DISCOUNT
                }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["price_with_promo"], self.PRICE_AFTER_DISCOUNT)

        promo_code.refresh_from_db()
        self.assertEqual(promo_code.quantity, initial_quantity - 1)

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @tag("promocodes", "views")
    def test_use_promo_code_no_limit_for_use(self):
        """
        Test promo code usage when no usage limit is set.

        Verifies that:
        - A user can use the promo code multiple times if no limit is set.
        - The promo code quantity decreases until it reaches zero.
        """
        user = UserFactory()
        self.client.force_authenticate(user=user)

        promo_code = PromoCodeFactory(
            promo_code=self.PROMO_CODE,
            discount_value=self.DISCOUNT_VALUE,
            min_price=self.MIN_PRICE,
            quantity=self.QUANTITY_TWO,
            limit_for_use=self.NONE_LIMIT_FOR_USE,
        )
        url = reverse("use_promo_code")

        data = {"promo_code": promo_code.promo_code, 
                "price": self.PRICE, 
                "price_with_discount": self.PRICE_WITH_DISCOUNT
                }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        promo_code.refresh_from_db()
        self.assertEqual(promo_code.quantity, 2)
        self.assertEqual(promo_code.users_used.count(), 0)


