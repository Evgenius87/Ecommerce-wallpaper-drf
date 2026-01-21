"""
This module defines models and utility functions for a feedback system, including
custom validation logic, choice enumerations, and a model to store feedback entries.

Functions:
    validate_file_size(file): Validates that the size of an uploaded file does not
                              exceed the specified limit (10 MB).

Classes:
    ServiceChoices: Enumeration for different service types.
    MessengerChoices: Enumeration for supported messenger platforms.
    FeedbackEntry: Model representing a feedback entry with fields for user details,
                   service type, feedback message, and an optional uploaded image.

Raises:
    ValidationError: If the uploaded file size exceeds the limit.
"""
from django.core.exceptions import ValidationError
from django.core.validators import (
    FileExtensionValidator,
    MaxLengthValidator,
    RegexValidator,
    URLValidator,
)
from django.db import models
from django.utils.translation import gettext_lazy as _

from api.v1.images.models import Images


def validate_file_size(value):
    """Checks the file size. Raises an error if the size exceeds 10MB."""
    max_size = 10 * 1024 * 1024
    
    if isinstance(value, Images):
        file_size = value.size
    else:
        raise ValidationError("The object is not an instance of Images.")

    if file_size > max_size:
        raise ValidationError(f"The file size exceeds the maximum allowed size of {max_size / 1024 / 1024} MB.")


class ServiceChoices(models.TextChoices):
    """
    Enumeration of available service types.

    Attributes:
        WALLPAPER_PRINTING (str): Code for wallpaper printing service.
        WALLPAPER_PASTING (str): Code for wallpaper pasting service.
        WALLPAPER_FULL (str): Code for full photo wallpaper service ('turnkey').
    """

    WALLPAPER_PRINTING = "WP", "Printing wallpapers"
    WALLPAPER_PASTING = "PA", "Pasting wallpaper"
    WALLPAPER_FULL = "FK", 'Photo Wallpapers "turnkey"'
    COUNSELING = "CS", "Consultation"


class MessengerChoices(models.TextChoices):
    """
    Enumeration of supported messenger platforms.

    Attributes:
        TELEGRAM (str): Code for Telegram.
        MESSENGER (str): Code for Facebook Messenger.
    """

    TELEGRAM = "TG", "Telegram"
    MESSENGER = "FB", "Messenger"


class FeedbackEntry(models.Model):
    """
    Model representing a feedback entry.

    Attributes:
        name (str): Optional name of the person providing feedback.
        phone (str): Phone number of the user in international format.
        messenger (str): Preferred messenger platform of the user.
        service_type (str): Type of service the feedback is about.
        resource_link (str): Optional URL link to a related resource.
        message (str): Feedback message, limited to 500 characters.
        uploaded_image (ImageField): Optional uploaded image (max 10MB, jpg/png).
        created_at (datetime): Timestamp when the feedback was created.
    """

    name = models.CharField(
        max_length=100,
        verbose_name=_("feedbacks__name"),
        blank=True,
        null=True,
        db_index=True,
    )
    phone = models.CharField(
        max_length=16,
        verbose_name=_("feedbacks__phone"),
        db_index=True,
    )
    messenger = models.CharField(
        max_length=2,
        choices=MessengerChoices.choices,
        verbose_name=_("feedbacks__messenger"),
        blank=True,
        null=True,
        db_index=True,
    )
    service_type = models.CharField(
        max_length=2,
        choices=ServiceChoices.choices,
        verbose_name=_("feedbacks__service_type"),
        db_index=True,
        blank=False,
        null=False,
    )
    resource_link = models.URLField(
        max_length=200,
        verbose_name=_("feedbacks__resource_link"),
        blank=True,
        null=True,
        validators=[URLValidator()],
        help_text=_("Link to the picture (other resource inclusive)"),
        db_index=True,
    )
    message = models.TextField(
        max_length=500,
        validators=[MaxLengthValidator(500)],
        verbose_name=_("feedbacks__message"),
        db_index=True,
        blank=False,
        null=False,
    )
    uploaded_image = models.OneToOneField(
        Images,
        on_delete=models.CASCADE,
        validators=[validate_file_size],
        blank=True,
        null=True,
        verbose_name=_("feedbacks__uploaded_image"),
        help_text=_("Type of files: jpg, png. Max size: 10MB."),
        db_index=True,
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name=_("feedbacks__created-at")
    )

    class Meta:
        """
        Metadata for the FeedbackEntry model.

        Attributes:
            verbose_name (str): Human-readable singular name of the model.
            verbose_name_plural (str): Human-readable plural name of the model.
            ordering (list): Default ordering of FeedbackEntry instances.
        """

        verbose_name = _("Feedback Entry")
        verbose_name_plural = _("Feedback Entries")
        ordering = ["-created_at"]

    def __str__(self):
        """
        String representation of a FeedbackEntry instance.

        Returns:
            str: Display name (name or 'Anonymous') and phone number.
        """
        
        name_display = self.name or "Anonymous"
        return f"{name_display} – {self.phone}"
