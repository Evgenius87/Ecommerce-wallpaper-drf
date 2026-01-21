from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxLengthValidator,
    MinValueValidator,
    MaxValueValidator,
    EmailValidator
)
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _
from api.v1.images.models import Images


def validate_file_size(value):
    """Validates that uploaded image size does not exceed 10MB."""
    max_size = 10 * 1024 * 1024
    if isinstance(value, Images):
        file_size = value.size
    else:
        raise ValidationError("The object is not an instance of Images.")
    if file_size > max_size:
        raise ValidationError("The file size exceeds the 10MB limit.")


class ModerationStatus(models.TextChoices):
    """Available moderation statuses for a review."""
    PENDING = "pending", _("Pending")
    APPROVED = "approved", _("Approved")
    REJECTED = "rejected", _("Rejected")


class ReviewEntry(models.Model):
    """
    Model representing a customer review entry.
    """

    name = models.CharField(
        max_length=50,
        verbose_name=_("review_name"),
        db_index=True
    )

    email = models.EmailField(
        verbose_name=_("review_email"),
        validators=[EmailValidator()],
        db_index=True
    )

    city = models.CharField(
        max_length=100,
        verbose_name=_("review_city"),
        blank=True,
        null=True,
        db_index=True
    )

    rating = models.PositiveSmallIntegerField(
        verbose_name=_("Rating"),
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        blank=True,       
        null=True,     
        db_index=True,
    )

    message = models.TextField(
        max_length=1000,
        validators=[MaxLengthValidator(1000)],
        verbose_name=_("review_message"),
        db_index=True
    )

    moderation_status = models.CharField(
        max_length=20,
        choices=ModerationStatus.choices,
        default=ModerationStatus.PENDING,
        verbose_name=_("review_moderation_status"),
        db_index=True
    )

    uploaded_images = models.ManyToManyField(
        Images,
        verbose_name=_("review_uploaded_images"),
        blank=True,
        related_name="reviews"
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="replies",
        verbose_name=_("review_parent")
    )

    is_company_reply = models.BooleanField(
        default=False,
        verbose_name=_("review_is_company_reply")
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("review_created_at")
    )

    helpful_count = models.PositiveIntegerField(default=0, verbose_name=_("review_helpful_count"))
    voted_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="voted_reviews",
        blank=True,
        verbose_name=_("Users who already voted"),
    )

    class Meta:
        verbose_name = _("Review")
        verbose_name_plural = _("Reviews")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.rating}★) – {self.city or '---'}"
