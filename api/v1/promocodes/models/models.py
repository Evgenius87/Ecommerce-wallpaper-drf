"""
Model definition for PromoCode.

This module defines the PromoCode model, which represents promotional codes
with attributes like discount type, validity period, usage limits, and relationships
to users. It also provides utility methods for managing and validating promo code usage.

Classes:
    PromoCode: Model representing a promotional code with attributes for discount,
               validity, user limits, and more.

Nested Classes:
    DiscountType: Enumeration of discount types (static or percentage).
"""
from django.db import models
from django.utils.translation import gettext_lazy as _

from api.v1.users.models.models import User


class PromoCode(models.Model):
    """
    Model representing a promotional code.

    Attributes:
        promo_code (str): Unique code for the promotion.
        date_start (DateField): Start date of the promo code's validity.
        date_end (DateField): End date of the promo code's validity.
        quantity (int): Total quantity of promo codes available.
        discount_type (str): Type of discount (static or percent).
        discount_value (DecimalField): Value of the discount.
        limit_for_use (int): Maximum number of times the promo code can be used
                             by a single user (optional).
        comment_for_manager (str): Optional comment for managers.
        creator (ForeignKey): User who created the promo code.
        users_used (ManyToManyField): Users who have used the promo code.
        min_price (DecimalField): Minimum price required for the promo code to be applicable.
        is_active (bool): Indicates whether the promo code is active.

    Methods:
        __str__(): Returns the promo code as a string.
        can_user_use_promo(user): Checks if a given user can use the promo code,
                                  considering usage limits and restrictions.

    Meta:
        verbose_name (str): Human-readable singular name of the model.
        verbose_name_plural (str): Human-readable plural name of the model.
    """

    class DiscountType(models.TextChoices):
        """
        Enumeration of discount types.

        Attributes:
            STATIC (str): Static discount type.
            PERCENT (str): Percentage-based discount type.
        """

        STATIC = "static", "Static"
        PERCENT = "percent", "Percent"

    promo_code = models.CharField(
        max_length=100, unique=True, verbose_name=_("promo__promo_code")
    )
    date_start = models.DateField(verbose_name=_("promo_date_start"))
    date_end = models.DateField(verbose_name=_("promo__date_end"))
    quantity = models.IntegerField(verbose_name=_("promo__quantity"))
    discount_type = models.CharField(
        max_length=10,
        choices=DiscountType.choices,
        verbose_name=_("promo__discount_type"),
    )
    discount_value = models.DecimalField(
        decimal_places=2, max_digits=19, verbose_name=_("promo__discount_value")
    )
    limit_for_use = models.IntegerField(
        blank=True, null=True, verbose_name=_("promo__limit_for_use")
    )
    comment_for_manager = models.TextField(
        blank=True, null=True, verbose_name=_("promo__comment_for_manager")
    )
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="creator",
        verbose_name=_("promo__creator"),
    )
    users_used = models.ManyToManyField(
        User,
        related_name="promocodes",
        blank=True,
        verbose_name=_("promo__users_used"),
    )
    min_price = models.DecimalField(
        decimal_places=2,
        max_digits=19,
        blank=True,
        null=True,
        verbose_name=_("promo__min_price"),
    )
    is_active = models.BooleanField(default=True, verbose_name=_("promo__is_active"))
    is_discount_price = models.BooleanField(default=False, verbose_name=_("promo_is_discount_price"))

    class Meta:
        verbose_name = _("promo__promo_code")
        verbose_name_plural = _("promo__promo_codes")

    def __str__(self):
        """
        Return the promo code as a string.

        Returns:
            str: The promo code value.
        """
        return self.promo_code

    def can_user_use_promo(self, user: User):
        """
        Check if a given user can use the promo code.

        Args:
            user (User): The user attempting to use the promo code.

        Returns:
            bool: True if the user can use the promo code, False otherwise.

        Validation criteria:
            - If `limit_for_use` is set, ensure the user's usage count and total usage count
              do not exceed the limit.
            - Otherwise, the user can use the promo code.
        """
        if self.limit_for_use:
            user_usage_count = self.users_used.filter(id=user.id).count()
            total_usage_count = self.users_used.count()
            can_use = (
                user_usage_count < self.limit_for_use
                and total_usage_count < self.limit_for_use
            )
        else:
            can_use = True
        return can_use
