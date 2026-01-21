"""
Tests for the PromoCode model.

This module contains test cases to validate the behavior and functionality of the PromoCode model.
It includes tests for promo code creation, user-specific restrictions, batch creation, and more.

Classes:
    PromoCodeModelAPITestCase: Test case class for validating PromoCode model behavior.

Constants:
    PROMO_CODE (str): A sample promo code for testing.
    LIMIT_FOR_USE (int): A limit on the number of times a promo code can be used by a user.
    USERS_COUNT (int): Total number of users used in the tests.
    USERS_WITH_PROMO (int): Number of users eligible to use the promo code in the tests.
    BATCH_USERS_COUNT (int): Number of users associated with a batch of promo codes.
    BATCH_PROMO_CODES (int): Number of promo codes created in a batch for testing.

Test Methods:
    - test_promo_code_creation: Validates the creation of a promo code.
    - test_can_user_use_promo: Tests user-specific restrictions on promo code usage.
    - test_promo_code_str_representation: Ensures the `__str__` method returns the promo code.
    - test_promo_code_without_users: Validates a promo code with no associated users.
    - test_promo_code_with_users: Ensures users can be associated with a promo code.
    - test_promo_code_create_batch_with_users: Validates batch creation of promo codes with users.
    - test_promo_code_build: Tests building a promo code instance without saving it to the database.
"""
from rest_framework.test import APITestCase
from django.test import tag

from api.v1.promocodes.factories.promocodes_factory import PromoCodeFactory
from api.v1.promocodes.models.models import PromoCode
from api.v1.users.factories.users_factory import UserFactory


class PromoCodeModelAPITestCase(APITestCase):
    """
    Test case class for validating PromoCode model behavior.

    This class includes tests for various aspects of the PromoCode model, such as:
    - Creation of promo codes.
    - Handling of user-specific usage limits.
    - String representation.
    - Batch creation of promo codes with associated users.
    - Validation of promo codes without saving them to the database.
    """

    PROMO_CODE = "TEST123"
    LIMIT_FOR_USE = 5
    USERS_COUNT = 6
    USERS_WITH_PROMO = 5
    BATCH_USERS_COUNT = 2
    BATCH_PROMO_CODES = 3

    @tag("promocodes", "models")
    def test_promo_code_creation(self):
        """
        Test the creation of a promo code.

        Asserts:
            - A promo code is successfully created.
            - The promo_code attribute matches the expected value.
        """
        promo_code = PromoCodeFactory(
            promo_code=self.PROMO_CODE,
        )
        self.assertEqual(PromoCode.objects.count(), 1)
        self.assertEqual(promo_code.promo_code, self.PROMO_CODE)

    @tag("promocodes", "models")
    def test_can_user_use_promo(self):
        """
        Test user-specific usage limits for a promo code.

        Asserts:
            - Users within the usage limit can use the promo code.
            - Users exceeding the usage limit cannot use the promo code.
        """
        promo_code = PromoCodeFactory(
            limit_for_use=self.LIMIT_FOR_USE,
        )
        users = [UserFactory() for _ in range(self.USERS_COUNT)]

        for i, user in enumerate(users):
            if i < self.USERS_WITH_PROMO:
                self.assertTrue(promo_code.can_user_use_promo(user))
                promo_code.users_used.add(user)
                promo_code.refresh_from_db()
            else:
                self.assertFalse(promo_code.can_user_use_promo(user))

        self.assertFalse(promo_code.can_user_use_promo(users[0]))

    @tag("promocodes", "models")
    def test_promo_code_str_representation(self):
        """
        Test the string representation of a promo code.

        Asserts:
            - The `__str__` method returns the promo_code attribute.
        """
        promo_code = PromoCodeFactory(promo_code=self.PROMO_CODE)
        self.assertEqual(str(promo_code), self.PROMO_CODE)

    @tag("promocodes", "models")
    def test_promo_code_without_users(self):
        """
        Test a promo code with no associated users.

        Asserts:
            - The promo code has zero associated users.
        """
        promo_code = PromoCodeFactory()
        self.assertEqual(promo_code.users_used.count(), 0)

    @tag("promocodes", "models")
    def test_promo_code_with_users(self):
        """
        Test a promo code with associated users.

        Asserts:
            - The promo code's user count matches the expected value.
            - All users are correctly associated with the promo code.
        """
        users = [UserFactory() for _ in range(self.USERS_WITH_PROMO)]
        promo_code = PromoCodeFactory(users_used=users)
        self.assertEqual(promo_code.users_used.count(), self.USERS_WITH_PROMO)
        for user in users:
            self.assertIn(user, promo_code.users_used.all())

    @tag("promocodes", "models")
    def test_promo_code_create_batch_with_users(self):
        """
        Test batch creation of promo codes with associated users.

        Asserts:
            - Each promo code in the batch has the expected user count.
            - All users are correctly associated with each promo code.
        """
        users = [UserFactory() for _ in range(self.BATCH_USERS_COUNT)]
        promo_codes = PromoCodeFactory.create_batch(
            self.BATCH_PROMO_CODES, users_used=users
        )
        for promo_code in promo_codes:
            self.assertEqual(promo_code.users_used.count(), self.BATCH_USERS_COUNT)
            for user in users:
                self.assertIn(user, promo_code.users_used.all())

    @tag("promocodes", "models")
    def test_promo_code_build(self):
        """
        Test building a promo code instance without saving it to the database.

        Asserts:
            - The built promo code has no database ID.
            - All required attributes are set, except those dependent on the database.
        """
        promo_code = PromoCodeFactory.build()
        self.assertIsNone(promo_code.id)

        self.assertIsNotNone(promo_code.promo_code)
        self.assertIsNotNone(promo_code.date_start)
        self.assertIsNotNone(promo_code.date_end)
        self.assertIsNotNone(promo_code.quantity)
        self.assertIsNotNone(promo_code.discount_type)
        self.assertIsNotNone(promo_code.discount_value)
        self.assertIsNotNone(promo_code.limit_for_use)
        self.assertIsNotNone(promo_code.creator)
        self.assertIsNotNone(promo_code.is_active)
        self.assertIsNotNone(promo_code.min_price)

        with self.assertRaises(ValueError):
            promo_code.users_used.count()
