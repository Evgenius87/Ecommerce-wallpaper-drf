"""
Admin configuration for the PromoCode model.

This module customizes the Django admin interface for managing PromoCode objects.
It defines how PromoCode instances are displayed, filtered, searched, and edited
within the admin panel.

Classes:
    PromoCodeAdmin: Custom admin interface for the PromoCode model.
"""
from django.contrib import admin

from api.v1.promocodes.models.models import PromoCode
from api.v1.promocodes.widgets.promo_code_widget import PromoCodeWidget


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    """
    Custom admin configuration for the PromoCode model.

    Attributes:
        list_display (list): Fields displayed in the admin model list view.
        list_display_links (list): Fields that link to the detailed view of an instance.
        list_editable (list): Fields editable directly from the list view.
        search_fields (list): Fields searchable in the admin interface.
        list_filter (list): Fields available for filtering in the admin interface.
    """

    list_display = [
        "id",
        "promo_code",
        "date_start",
        "date_end",
        "quantity",
        "min_price",
        "is_active",
    ]
    list_display_links = ["id", "promo_code"]
    list_editable = [
        "is_active",
    ]
    search_fields = [
        "promo_code",
    ]
    list_filter = ["date_start", "date_end", "is_active"]

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "promo_code":
            kwargs["widget"] = PromoCodeWidget
        return super().formfield_for_dbfield(db_field, request, **kwargs)
