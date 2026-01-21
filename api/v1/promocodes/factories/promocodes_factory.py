"""
Factory for creating PromoCode instances.

This module defines a factory for generating instances of the PromoCode model
using the Factory Boy library. The factory provides realistic default values
for all fields, as well as support for customization and post-generation logic.

Classes:
    PromoCodeFactory: A factory for creating PromoCode instances.
"""
import factory
from django.utils import timezone

from api.v1.promocodes.models.models import PromoCode
from api.v1.users.factories.users_factory import UserFactory


class PromoCodeFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating instances of the PromoCode model.

    Attributes:
        promo_code (str): A unique promo code generated sequentially (e.g., "PROMO1").
        date_start (datetime): The start date of the promo code, set to the current time.
        date_end (datetime): The end date of the promo code, 30 days from the current time.
        quantity (int): A random integer representing the quantity of promo codes available.
        discount_type (str): The discount type, either static or percentage-based.
        discount_value (Decimal): A randomly generated decimal value representing the discount.
        limit_for_use (int): A random integer representing the maximum usage limit for a user.
        creator (User): A user instance representing the creator of the promo code.
        is_active (bool): Indicates whether the promo code is active (default: True).
        min_price (Decimal): A randomly generated minimum price required to apply the promo code.

    Methods:
        users_used(create, extracted, **kwargs): Adds users to the `users_used` field
                                                 after the promo code is created.

    Meta:
        model (PromoCode): The model associated with this factory.
    """

    class Meta:
        model = PromoCode

    promo_code = factory.Sequence(lambda n: f"PROMO{n}")
    date_start = factory.LazyFunction(timezone.now)
    date_end = factory.LazyFunction(
        lambda: timezone.now() + timezone.timedelta(days=30)
    )
    quantity = factory.Faker("random_int", min=1, max=100)
    discount_type = factory.Iterator(
        [PromoCode.DiscountType.STATIC, PromoCode.DiscountType.PERCENT]
    )
    discount_value = factory.Faker(
        "pydecimal", left_digits=2, right_digits=2, positive=True
    )
    limit_for_use = factory.Faker("random_int", min=1, max=10)
    creator = factory.SubFactory(UserFactory)
    is_active = True
    min_price = factory.Faker("pydecimal", left_digits=8, right_digits=2, positive=True)

    @factory.post_generation
    def users_used(self, create, extracted, **kwargs):
        """
        Add users to the `users_used` field after the promo code is created.

        Args:
            create (bool): Indicates whether the promo code instance was saved to the database.
            extracted (list): A list of users to associate with the promo code.
            **kwargs: Additional keyword arguments.

        If `extracted` is provided, the users in the list are added to the `users_used` field.
        """
        if not create:
            return

        if extracted:
            for user in extracted:
                self.users_used.add(user)
