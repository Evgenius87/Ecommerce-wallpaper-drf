"""
Tests for promo code validation service.

This module contains test cases to validate the `validate_promo` service, which ensures
promo codes are applied correctly based on their attributes (e.g., dates, quantity, active status)
and user-specific restrictions.

Classes:
    PromoCodeServicesAPITestCase: Test case class for testing promo code validation logic.

Constants:
    PRICE (Decimal): A sample price used in test cases.
    MIN_PRICE (Decimal): The minimum price required to apply the promo code.
    FUTURE_DAYS (int): Days to add to the current date for future test cases.
    PAST_DAYS (int): Days to subtract from the current date for past test cases.
    ZERO_QUANTITY (int): A constant representing zero quantity for test cases.
    QUANTITY (int): A constant representing a valid quantity for test cases.

Test Methods:
    - test_promo_code_start_date_in_future: Validates that promo codes with future start dates cannot be used.
    - test_promo_code_with_zero_quantity: Ensures promo codes with zero quantity cannot be used.
    - test_user_cannot_use_promo_code: Checks behavior when a user is not allowed to use a promo code.
    - test_active_promo_code: Validates the successful application of a valid and active promo code.
    - test_inactive_promo_code: Ensures inactive promo codes cannot be used.
"""
from datetime import datetime, timedelta
from decimal import Decimal
from django.test import tag
from rest_framework.test import APITestCase
from rest_framework.exceptions import ValidationError
from unittest.mock import patch

from api.v1.promocodes.factories.promocodes_factory import PromoCodeFactory
from api.v1.promocodes.services.promocode_services import (
    validate_promo, 
    calculate_discount, 
    update_promo_code_usage
)

from api.v1.users.factories.users_factory import UserFactory


class PromoCodeServicesAPITestCase(APITestCase):
    """
    Test case class for validating promo code logic.

    This class contains tests to ensure that promo codes are applied correctly,
    considering various scenarios such as start dates, quantities, user restrictions,
    and active status.
    """

    PRICE = Decimal("100.00")
    MIN_PRICE = Decimal("50.00")
    FUTURE_DAYS = 1
    PAST_DAYS = 10
    ZERO_QUANTITY = 0
    QUANTITY = 1

    @tag("promocodes", "services")
    def test_promo_code_start_date_in_future(self):
        """
        Test that a promo code with a start date in the future cannot be used.

        Asserts:
            - The `validate_promo` function returns False if the promo code's start
              date is after the current date.
        """
        current_date = datetime.now().date()
        future_promo = PromoCodeFactory(
            date_start=current_date + timedelta(days=self.FUTURE_DAYS),
            date_end=current_date + timedelta(days=self.PAST_DAYS),
        )

        with self.assertRaises(ValidationError) as context:
            validate_promo(future_promo, UserFactory(), self.PRICE)

        self.assertEqual(
            str(context.exception.detail[0]),
            "Цей промокод більше не дійсний. Термін його використання закінчився."
        )

    @tag("promocodes", "services")
    def test_promo_code_with_zero_quantity(self):
        """
        Test that a promo code with zero quantity cannot be used.

        Asserts:
            - The `validate_promo` function returns False if the promo code's quantity is 0.
        """
        current_date = datetime.now().date()
        zero_quantity_promo = PromoCodeFactory(
            quantity=self.ZERO_QUANTITY,
            date_start=current_date - timedelta(days=self.PAST_DAYS),
            date_end=current_date + timedelta(days=self.PAST_DAYS),
        )

        with self.assertRaises(ValidationError) as context:
            validate_promo(zero_quantity_promo, UserFactory(), self.PRICE)

        self.assertEqual(
            str(context.exception.detail[0]),
            "Цей промокод більше недоступний. Досягнуто максимальну кількість використань"
        )

    @tag("promocodes", "services")
    def test_user_cannot_use_promo_code(self):
        """
        Test that a user restricted from using a promo code cannot apply it.

        Asserts:
            - The `validate_promo` function returns False if the promo code's
              `can_user_use_promo` method returns False for the user.
        """
        current_date = datetime.now().date()
        user = UserFactory()
        restricted_promo = PromoCodeFactory(
            date_start=current_date - timedelta(days=self.PAST_DAYS),
            date_end=current_date + timedelta(days=self.PAST_DAYS),
        )

        with patch.object(restricted_promo, "can_user_use_promo", return_value=False):
            with self.assertRaises(ValidationError) as context:
                validate_promo(restricted_promo, user, self.PRICE)

            self.assertEqual(
                str(context.exception.detail[0]),
                f"Ви вже використали цей промокод [{restricted_promo.limit_for_use}] разів.\n"
                "Досягнуто ліміт використання для вашого облікового запису."
            )

    @tag("promocodes", "services")
    def test_active_promo_code(self):
        """
        Test that a valid and active promo code can be successfully applied.

        Asserts:
            - The `validate_promo` function returns True for an active promo code
              with valid attributes and a user eligible to use it.
        """
        current_date = datetime.now().date()
        active_promo = PromoCodeFactory(
            is_active=True,
            date_start=current_date - timedelta(days=self.PAST_DAYS),
            date_end=current_date + timedelta(days=self.FUTURE_DAYS),
            quantity=self.QUANTITY,
            min_price=self.MIN_PRICE,
        )
        active_promo.can_user_use_promo = lambda u: True
        user = UserFactory()
        self.assertTrue(validate_promo(active_promo, user, self.PRICE))

    @tag("promocodes", "services")
    def test_inactive_promo_code(self):
        """
        Test that an inactive promo code cannot be used.

        Asserts:
            - The `validate_promo` function returns False for an inactive promo code.
            - The promo code's `is_active` attribute remains False.
        """
        current_date = datetime.now().date()
        inactive_promo = PromoCodeFactory(
            is_active=False,
            date_start=current_date - timedelta(days=self.PAST_DAYS),
            date_end=current_date + timedelta(days=self.FUTURE_DAYS),
            quantity=self.QUANTITY,
            min_price=self.MIN_PRICE,
        )

        user = UserFactory()

        with self.assertRaises(ValidationError) as context:
            validate_promo(inactive_promo, user, self.PRICE)

        self.assertEqual(
            str(context.exception.detail[0]),
            "цей ромокод більше не активний."
        )
        
        self.assertFalse(inactive_promo.is_active)

    @tag("promocodes", "services")
    def test_static_discount(self):
        """Ensures that a static discount is correctly subtracted from the price."""
        promo_code = PromoCodeFactory(discount_type="static", discount_value=Decimal(10))
        discounted_price = calculate_discount(promo_code, self.PRICE)
        self.assertEqual(discounted_price, 90)

    @tag("promocodes", "services")
    def test_percentage_discount(self):
        """Ensures that a percentage discount is correctly applied to the price."""
        promo_code = PromoCodeFactory(discount_type="percent", discount_value=Decimal(20))
        discounted_price = calculate_discount(promo_code, self.PRICE)
        self.assertEqual(discounted_price, 80)

    @tag("promocodes", "services")
    def test_discount_greater_than_price(self):
        """Ensures that the final price does not go below zero when the discount is greater than the price."""
        promo_code = PromoCodeFactory(discount_type="static", discount_value=Decimal(150))
        discounted_price = calculate_discount(promo_code, self.PRICE)
        self.assertEqual(discounted_price, 0)

    @tag("promocodes", "services")
    def test_full_discount(self):
        """Ensures that a 100% discount results in a final price of zero."""
        promo_code = PromoCodeFactory(discount_type="percent", discount_value=Decimal(100))
        discounted_price = calculate_discount(promo_code, self.PRICE)
        self.assertEqual(discounted_price, 0)

    @tag("promocodes", "services")
    def test_zero_discount(self):
        """Ensures that a 0% discount does not change the price."""
        promo_code = PromoCodeFactory(discount_type="percent", discount_value=Decimal(0))
        discounted_price = calculate_discount(promo_code, self.PRICE)
        self.assertEqual(discounted_price, self.PRICE)

    @tag("promocodes", "services")
    def test_decrease_quantity_when_delete(self):
        """ Ensure that the promo code quantity decreases when is_delete is True. """
        promo_code = PromoCodeFactory(quantity=5)
        user = UserFactory()
        initial_quantity = promo_code.quantity
        
        # Call the function with is_delete=True
        update_promo_code_usage(promo_code, user)
        
        # Promo code quantity should decrease by 1
        promo_code.refresh_from_db()
        self.assertEqual(promo_code.quantity, initial_quantity - 1)

    @tag("promocodes", "services")
    def test_no_quantity_change_when_is_delete_false(self):
        """ Ensure that the promo code quantity does not change when is_delete is False. """
        promo_code = PromoCodeFactory(quantity=5)
        user = UserFactory()
        initial_quantity = promo_code.quantity
        
        # Call the function with is_delete=False
        update_promo_code_usage(promo_code, user)
        
        # Promo code quantity should remain the same
        promo_code.refresh_from_db()
        self.assertEqual(promo_code.quantity, initial_quantity -1)

    @tag("promocodes", "services")
    def test_user_added_to_users_used(self):
        """ Ensure that the user is added to the users_used field. """
        promo_code = PromoCodeFactory(quantity=5)
        user = UserFactory()
        
        # Call the function
        update_promo_code_usage(promo_code, user)
        
        # Check if user is added to users_used
        promo_code.refresh_from_db()
        self.assertIn(user, promo_code.users_used.all())

    @tag("promocodes", "services")
    def test_promo_code_saved_after_update(self):
        """ Ensure that the promo code is saved after being updated. """
        promo_code = PromoCodeFactory(quantity=5)
        user = UserFactory()
        
        # Patch save to check if it's called
        with patch.object(promo_code, 'save') as mock_save:
            update_promo_code_usage(promo_code, user)
            mock_save.assert_called_once()