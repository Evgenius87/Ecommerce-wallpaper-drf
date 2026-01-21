"""Admin configuration for the Orders module in the ArtDealer project.

This module defines admin configurations for managing orders, order items, 
and additional options in the Django admin interface. It includes nested inlines 
and versioning support.

Admin Classes:
    - AdditionalInline: Inline admin for managing additional order options.
    - OrderItemInline: Inline admin for managing order items with nested additional options.
    - OrderAdmin: Admin interface for managing orders with inlines and additional features.

Methods:
    - create_pdf: Generates a link to download the order PDF from the admin interface.

Example Usage:
    In Django admin panel, orders will be displayed with inline order items and 
    additional options for easy management.

"""
from django.contrib import admin
from django.urls import reverse
from django.utils.safestring import mark_safe
from nested_admin.nested import NestedModelAdmin, NestedStackedInline
from reversion.admin import VersionAdmin

from api.v1.orders.models.models import Additional, Order, OrderItem


class AdditionalInline(NestedStackedInline):
    """
    Inline admin configuration for managing additional order options.
    """

    model = Additional
    extra = 0
    fields = ["is_premium", "is_with_glue", "is_covering_varnish"]


class OrderItemInline(NestedStackedInline):
    """Inline admin configuration for managing order items with additional options."""

    inlines = [AdditionalInline]
    model = OrderItem
    extra = 0
    fields = [
        "id",
        "width",
        "height",
        "area",
        "texture_fk",
        "service_city",
        "price",
        "product_fk",
        "display_image",
        "crop_image",
        "custom_image",
    ]
    readonly_fields = ["area", "display_image"]
    exclude = ["is_divided_into_rolls"]

    def display_image(self, obj):
        """Display the order item image in admin.

        Shows either crop_image or custom_image, prioritizing crop_image if both exist.

        Args:
            obj (OrderItem): The order item instance.

        Returns:
            str: HTML with an img tag displaying the image or a message if no image is found.
        """
        if obj.crop_image:
            return mark_safe(f'<img src="{obj.crop_image.url}" height="150" />')
        elif obj.custom_image:
            return mark_safe(f'<img src="{obj.custom_image.url}" height="150" />')
        return "No image available"

    display_image.short_description = "Order Image Preview"


@admin.register(Order)
class OrderAdmin(NestedModelAdmin, VersionAdmin):
    """
    Admin configuration for managing orders, including inlines and actions.
    """

    inlines = [OrderItemInline]
    list_display = [
        "id",
        "user_fk",
        "format_metadata",
        "created_at",
        "is_quick_order",
        "create_pdf",
    ]
    list_filter = ["created_at"]
    search_fields = ["metadata", "is_quick_order"]
    list_display_links = ["id", "format_metadata"]
    ordering = ["-created_at"]
    readonly_fields = ["user_fk", "format_metadata", "promo_code_fk", "created_at", "create_pdf"]
    exclude = ["metadata"]

    fieldsets = [
        (
            "Order Information",
            {
                "fields": [
                    "user_fk",
                    "format_metadata",
                    "promo_code_fk",
                    "order_price",
                    "promocode_discount",
                    "total_price",
                    "payment_type",
                    "is_quick_order",
                    "created_at",
                    "comment",
                    "create_pdf"
                ]
            }
        ),
        (
            "Delivery Information",
            {
                "fields": ["delivery_fk"]
            }
        )
    ]

    def has_add_permission(self, request):
        """
        Disable the ability to add new orders through the admin interface.

        Args:
            request: The current request object.

        Returns:
            bool: Always returns False to prevent adding new orders.
        """
        return False

    def format_metadata(self, obj):
        """Format the metadata JSON into a readable HTML format.

        Args:
            obj (Order): The order object with metadata.

        Returns:
            str: HTML-formatted metadata content.
        """
        if not obj.metadata:
            return "-"

        formatted_data = []

        # Приоритет порядка полей
        field_order = ["first_name", "last_name", "email", "phone"]
        displayed_fields = set()

        # Сначала добавляем поля в заданном порядке
        for field in field_order:
            if field in obj.metadata:
                formatted_data.append(f"<strong>{field}</strong>: {obj.metadata[field]}")
                displayed_fields.add(field)

        # Добавляем остальные поля, если есть
        for key, value in obj.metadata.items():
            if key not in displayed_fields:
                formatted_data.append(f"<strong>{key}</strong>: {value}")

        return mark_safe("<br>".join(formatted_data))

    format_metadata.short_description = "User Metadata"

    def create_pdf(self, instance):
        """Generate a link to download the order PDF from the admin panel.

        Args:
            instance (Order): The order instance.

        Returns:
            str: A safe HTML link to download the order PDF.
        """
        pdf_url = reverse("create_pdf", args=[instance.id])
        return mark_safe(f"<a href='{pdf_url}'>Download PDF</a>")

    create_pdf.short_description = "Order PDF"