"""
Admin configuration for the FeedbackEntry model.

This module customizes the Django admin interface for managing feedback entries.
It includes display, filtering, search, and read-only settings for the model.

Classes:
    FeedbackEntryAdmin: Custom admin interface for the FeedbackEntry model.
"""
from django.contrib import admin
from django.utils.safestring import mark_safe

from api.v1.feedbacks.models.models import FeedbackEntry


@admin.register(FeedbackEntry)
class FeedbackEntryAdmin(admin.ModelAdmin):
    """
    Custom admin configuration for the FeedbackEntry model.

    Attributes:
        list_display (tuple): Fields displayed in the admin model list view.
        list_filter (tuple): Fields available for filtering in the admin interface.
        search_fields (tuple): Fields searchable in the admin interface.
        readonly_fields (tuple): Fields that are read-only in the admin interface.
        fieldsets (tuple): Grouped layout of fields in the admin model detail view.
    """
    
    list_display = (
        "name",
        "phone",
        "messenger",
        "service_type",
        "resource_link",
        "message",
        "display_image",
        "uploaded_image",
        "created_at",
    )
    list_filter = ("created_at", "service_type", "messenger")
    search_fields = ("name", "phone", "service_type", "messenger")
    readonly_fields = ("created_at", "display_image",)

    fieldsets = (
        (
            "Data",
            {
                "fields": (
                    "name",
                    "phone",
                    "message",
                    "messenger",
                    "service_type",
                    "resource_link",
                    "display_image",
                    "uploaded_image",
                )
            },
        ),
        ("Date Information", {"fields": ("created_at",)}),
    )

    def display_image(self, obj):
        """Display the order item image in admin.

        Shows either crop_image or custom_image, prioritizing crop_image if both exist.

        Args:
            obj (OrderItem): The order item instance.

        Returns:
            str: HTML with an img tag displaying the image or a message if no image is found.
        """
        if obj.uploaded_image:
            return mark_safe(f'<img src="{obj.uploaded_image.url}" height="150" />')
        return "No image available"

    display_image.short_description = "Feedback Image Preview"
