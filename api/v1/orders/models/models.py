"""Models for order management in the ArtDealer project.

This module defines database models for handling orders, order items, deliveries, and 
additional options related to product orders. It includes functionality for order creation, 
top product analytics, and data relationships between orders and products.

Models:
    - Delivery: Represents order delivery details, including city and department.
    - Order: Stores order-related data such as user info, payment type, and metadata.
    - OrderItem: Represents individual order items with properties such as dimensions, price, and product references.
    - Additional: Contains optional additional services such as glue, varnish, and premium packaging.

Example Usage:
    # Creating a new order with delivery details
    delivery_data = {
        "delivery_city_np": "Kyiv",
        "delivery_department_np": "№1"
    }
    delivery = Delivery.create_by_delivery_data(delivery_data)
    
    order_data = {
        "user_fk": user_instance,
        "delivery_fk": delivery,
        "payment_type": Order.PaymentType.FULL,
        "comment": "Urgent delivery required",
        "is_quick_order": False,
        "promo_code_fk": promo_code_instance
    }
    order = Order.create_by_order_data(order_data)
"""
from django.db import models
from django.db.models import Count, Sum, F
from django.utils.translation import gettext_lazy as _
from decimal import Decimal

from api.v1.textures.models.models import Textures
from api.v1.users.models.models import User
from api.v1.images.models.models import Images
from api.v1.promocodes.services.promocode_services import calculate_discount

class Delivery(models.Model):
    """
    Model representing order delivery details, including city and department.
    """

    delivery_city_np = models.CharField(
        max_length=100,
        verbose_name=_("order__delivery_city_nova_posta"),
    )
    delivery_department_np = models.CharField(
        max_length=100,
        verbose_name=_("order__delivery_department_nova_posta"),
    )

    class Meta:
        verbose_name = _("Delivery")
        verbose_name_plural = _("Deliveries")

    def __str__(self):
        return f"{self.delivery_city_np} - {self.delivery_department_np}"

    @classmethod
    def create_by_delivery_data(cls, delivery_data: dict):
        """
        Creates a new delivery instance from provided data.
        """
        return cls.objects.create(**delivery_data)


class Order(models.Model):
    """
    Model representing an order, containing user details, payment type, and order items.
    """


    class PaymentType(models.TextChoices):
        FULL = "full", _("Full Payment")
        PARTIAL = "partial", _("Partial Payment")

    user_fk = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="orders",
        null=True,
        blank=True,
        verbose_name=_("order__user"),
    )
    metadata = models.JSONField(
        null=True, blank=True, verbose_name=_("order_item__metadata")
    )
    comment = models.TextField(null=True, blank=True, verbose_name=_("order__comment"))
    delivery_fk = models.ForeignKey(
        Delivery,
        on_delete=models.CASCADE,
        related_name="orders",
        null=True,
        blank=True,
        verbose_name=_("order__delivery"),
    )
    payment_type = models.CharField(
        max_length=100,
        choices=PaymentType.choices,
        verbose_name=_("order__payment_type"),
    )
    is_quick_order = models.BooleanField(
        default=True, verbose_name=_("order__is_quick_order")
    )
    promo_code_fk = models.ForeignKey(
        "promocodes.PromoCode",
        on_delete=models.SET_NULL,
        related_name="orders",
        null=True,
        blank=True,
        verbose_name=_("order__promo_code"),
    )
    order_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_("order_price"),
    )
    promocode_discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_("order_promocode_discount"),
    )
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_("order_total_price"),
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name=_("order__created")
    )

    class Meta:
        verbose_name = _("Order")
        verbose_name_plural = _("Orders")

    def __str__(self):
        return f"{self.id} - {self.created_at}"

    from django.db.models import Sum, F
    from decimal import Decimal

    # def save(
    #         self, force_insert=False, force_update=False, using=None, update_fields=None
    # ):
    #     # Спочатку зберігаємо об'єкт, щоб мати доступ до related objects
    #     if not self.pk:
    #         super().save(force_insert, force_update, using, update_fields)
    #
    #     # Використовуємо агрегацію для підрахунку загальної ціни
    #     total_price_aggregate = self.order_items.aggregate(
    #         total=Sum(F('price') * F('quantity'))
    #     )
    #
    #     self.order_price = total_price_aggregate['total'] or Decimal('0.00')
    #
    #     # Обчислюємо знижку якщо є промокод
    #     if self.promo_code_fk:
    #         self.total_price = calculate_discount(self.promo_code_fk, self.order_price)
    #     else:
    #         self.total_price = self.order_price
    #
    #     # Обчислюємо суму знижки
    #     self.promocode_discount = self.order_price - self.total_price
    #
    #     # Зберігаємо остаточний результат
    #     super().save(force_insert, force_update, using, update_fields)

    def save(self, force_insert=False, force_update=False, using=None, update_fields=None):
        """
        Оновлений метод save з правильним обчисленням цін
        """
        # Якщо це новий об'єкт, спочатку зберігаємо його з початковими значеннями
        is_new = self.pk is None
        if is_new:
            self.order_price = self.order_price or Decimal('0.00')
            self.total_price = self.total_price or Decimal('0.00')
            self.promocode_discount = self.promocode_discount or Decimal('0.00')
            super().save(force_insert, force_update, using, update_fields)
            return

        # Для існуючих об'єктів обчислюємо ціни
        self.calculate_prices()
        super().save(force_insert=False, force_update=True, using=using, update_fields=update_fields)

    def calculate_prices(self):
        """
        Обчислює ціни замовлення на основі order_items
        """
        # Обчислюємо загальну ціну order_items
        total_price_aggregate = self.order_items.aggregate(
            total=Sum(F('price') * F('quantity'))
        )

        self.order_price = total_price_aggregate['total'] or Decimal('0.00')

        # Обчислюємо знижку якщо є промокод
        if self.promo_code_fk:
            self.total_price = calculate_discount(self.promo_code_fk, self.order_price)
        else:
            self.total_price = self.order_price

        # Обчислюємо суму знижки
        self.promocode_discount = self.order_price - self.total_price

    def recalculate_and_save(self):
        """
        Публічний метод для перерахунку цін та збереження
        """
        self.calculate_prices()
        self.save()

    @classmethod
    def create_by_order_data(cls, order_data: dict):
        """
        Creates a new order instance from provided data.
        """
        return cls.objects.create(**order_data)


class OrderItem(models.Model):
    """
    Model representing an item within an order, including product details and pricing.
    """

    width = models.CharField(
        max_length=10, null=True, blank=True, verbose_name=_("order_item__width")
    )
    height = models.CharField(
        max_length=10, null=True, blank=True, verbose_name=_("order_item__height")
    )
    area = models.CharField(
        max_length=10, null=True, blank=True, verbose_name=_("order_item__area")
    )
    is_size_with_margin = models.BooleanField(
        default=False, verbose_name=_("order_item__is_size_with_margin")
    )
    is_divided_into_rolls = models.BooleanField(
        default=False, verbose_name=_("order_item__is_divided_into_rolls")
    )
    texture_fk = models.ForeignKey(
        Textures,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="order_item_structure",
    )
    service_city = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        default=None,
        verbose_name=_("order_item__service_city"),
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_("order_item__price"),
    )
    quantity = models.PositiveIntegerField(
        default=1, verbose_name=_("order_item__quantity")
    )
    order_fk = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="order_items"
    )
    product_fk = models.ForeignKey(
        "products.Products",
        on_delete=models.CASCADE,
        related_name="order_items",
        null=True,
    )
    crop_image = models.OneToOneField(
        Images,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="crop_order_item",
        verbose_name=_("order__crop_image"),
    )
    custom_image = models.OneToOneField(
        Images,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="custom_order_item",
        verbose_name=_("order__image"),
    )
    custom_color = models.CharField(
        max_length=100, null=True, blank=True, verbose_name=_("order_item__color")
    )

    class Meta:
        verbose_name = _("Order Item")
        verbose_name_plural = _("Order Items")

    def __str__(self):
        product_name = self.product_fk.name if self.product_fk else "Custom Order"
        return f"{self.id} - {product_name}"

    def save(
        self, force_insert=False, force_update=False, using=None, update_fields=None
    ):
        """
        Calculate the area if width and height are provided before saving.
        """
        if self.width and self.height:
            self.area = float(self.width) * float(self.height)
        super().save(force_insert, force_update, using, update_fields)
        if self.order_fk:
            self.order_fk.recalculate_and_save()

    def delete(self, using=None, keep_parents=False):
        """
        Override delete to update order prices after deletion
        """
        order = self.order_fk
        super().delete(using, keep_parents)

        # Оновлюємо ціни замовлення після видалення item
        if order:
            order.recalculate_and_save()

    @classmethod
    def get_top_products(cls, limit):
        """
        Returns top selling products based on order count.
        """
        return (
            cls.objects.values("product_fk")
            .annotate(total_sales=Count("product_fk"))
            .order_by("-total_sales")[:limit]
        )


class Additional(models.Model):
    """
    Model for storing additional options for an order item.
    """
    
    is_premium = models.BooleanField(
        default=False, verbose_name=_("additional__is_premium")
    )
    is_with_glue = models.BooleanField(
        default=False, verbose_name=_("additional__is_with_glue")
    )
    is_covering_varnish = models.BooleanField(
        default=False, verbose_name=_("additional__is_covering_varnish")
    )
    order_item_fk = models.OneToOneField(
        OrderItem, null=True, on_delete=models.CASCADE, related_name="additional"
    )

    class Meta:
        verbose_name = _("Additional")
        verbose_name_plural = _("Additionals")
