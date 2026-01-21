"""
Validation logic for promo codes.

This module provides a function to validate promo codes based on various
criteria, such as date validity, user eligibility, and price thresholds.

Functions:
    validate_promo(promo_code, user, price): Validates whether a given promo code 
                                            can be applied by a specific user
                                            for a specific price.
"""
from datetime import datetime
from decimal import Decimal
from rest_framework.exceptions import ValidationError
from django.utils import translation
from django.utils.translation import gettext_lazy as _

from api.v1.promocodes.models.models import PromoCode
from api.v1.users.models.models import User


translation.activate('uk')


def validate_promo(promo_code: PromoCode, user: User, price: int) -> bool:
    """
    Validate a promo code based on various conditions.

    Args:
        promo_code (PromoCode): The promo code to validate.
        user (User): The user attempting to use the promo code.
        price (int): The price to validate against the promo code's minimum price.

    Raises:
        ValidationError: If the promo code is invalid for any reason.

    Returns:
        bool: True if the promo code is valid.
    """
    current_date = datetime.now().date()

    if promo_code.date_start > current_date or promo_code.date_end < current_date:
        raise ValidationError(_("Цей промокод більше не дійсний. Термін його використання закінчився."))

    if promo_code.quantity == 0:
        raise ValidationError(_("Цей промокод більше недоступний. Досягнуто максимальну кількість використань"))

    if not user.is_anonymous and not promo_code.can_user_use_promo(user):
        raise ValidationError(_(
            "Ви вже використали цей промокод [{}] разів.\n"
            "Досягнуто ліміт використання для вашого облікового запису."
        ).format(promo_code.limit_for_use))

    if promo_code.min_price and promo_code.min_price > price:
        raise ValidationError(_(
            "Мінімальна сума замовлення для використання цього промокоду – [{}] грн."
        ).format(promo_code.min_price))

    if not promo_code.is_active:
        raise ValidationError(_("цей ромокод більше не активний."))

    if (promo_code.date_start > current_date or promo_code.date_end < current_date) and (
        promo_code.min_price and promo_code.min_price > price):
        raise ValidationError(_(
            "Цей промокод більше не дійсний. Термін його використання закінчився .\n"
            "інімальна сума замовлення для цього промокоду [{}] грн."
        ).format(promo_code.min_price))

    return True

def calculate_discount(promo_code_obj: PromoCode, price: Decimal) -> Decimal:
    price = Decimal(price)
    if promo_code_obj.discount_type == PromoCode.DiscountType.STATIC:
        static_discount = max(0, price - promo_code_obj.discount_value)
        return static_discount
    else:
        percent_discount = max(0, price * (Decimal(1) - promo_code_obj.discount_value / Decimal(100)))
        return percent_discount
    
def update_promo_code_usage(promo_code_obj: PromoCode, user: User):
    promo_code_obj.quantity -= 1

    if not user.is_anonymous:
        promo_code_obj.users_used.add(user)
    promo_code_obj.save()

def get_promo_code(promo_code: str) -> PromoCode:
    try:
        promo_code_obj = PromoCode.objects.get(promo_code=promo_code)
    except PromoCode.DoesNotExist:
        raise ValidationError("Введений промокод недійсний. Перевірте правильність введення.")
    return promo_code_obj
