"""Serializer for handling feedback data in the ArtDealer project.

This module defines the `FeedbackSerializer`, which is responsible for validating and
serializing feedback data submitted by users. It maps to the `FeedbackEntry` model and
provides customizable validation rules for each field.

Classes:
    FeedbackSerializer: A serializer for the `FeedbackEntry` model.

Attributes:
    Meta (class): Defines model fields and additional validation constraints.

Example:
    Example request data to be validated by this serializer:

        {
            "name": "John Doe",
            "phone": "+1234567890",
            "messenger": "WhatsApp",
            "service_type": "Consultation",
            "resource_link": "https://example.com",
            "message": "I am interested in your services.",
            "uploaded_image": null
        }
"""
from rest_framework import serializers
from drf_spectacular.utils import extend_schema_serializer, OpenApiExample
import re

from api.v1.feedbacks.models.models import FeedbackEntry


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            name="Valid Feedback Example",
            value={
          "message": "Дякуємо, ми зв'яжемося з вами найближчим часом щодо послуги: Printing wallpapers!"
        },
            description="A valid feedback submission with all fields properly filled.",
            request_only=True,
        ),
        OpenApiExample(
            name="Minimal Feedback Example",
            value={
                "phone": "+9876543210",
            },
            description="A minimal valid feedback submission with only required fields.",
            request_only=True,
        ),
        OpenApiExample(
            name="Invalid Feedback Example",
            value={
                "phone": "invalid_phone",
                "service_type": "",
            },
            description="An invalid feedback submission with missing required fields and incorrect phone format.",
            request_only=True,
        ),
    ]
)
class FeedbackSerializer(serializers.ModelSerializer):
    """
    Serializer for feedback entries.
    """

    class Meta:
        """
        Meta options for the FeedbackSerializer.
        """

        model = FeedbackEntry
        fields = [
            "id",
            "name",
            "phone",
            "messenger",
            "service_type",
            "resource_link",
            "message",
            "uploaded_image",
            "created_at",
        ]
        extra_kwargs = {
            "name": {"required": False, "allow_null": True, "allow_blank": True},
            "phone": {"required": True},
            "messenger": {"required": False},
            "service_type": {"required": True},
            "resource_link": {
                "required": False,
                "allow_null": True,
                "allow_blank": True,
            },
            "message": {"required": False, "allow_null": True, "allow_blank": True},
            "uploaded_image": {"required": False, "allow_null": True},
        }

    def validate_phone(self, value):
        """
        Validate phone number format.
        Accepts formats: +380871234556 or +38(097) 123-45-67
        Normalizes to +XXXXXXXXXX format.
        """
        if not value.startswith("+"):
            raise serializers.ValidationError("Номер телефону повинен починатися з '+'.")

        digits = re.sub(r"\D", "", value)

        if not 10 <= len(digits) <= 16:
            raise serializers.ValidationError("Неправильний формат телефону. Використовуйте формат +380XXXXXXXXX.")

        return f"+{digits}"



