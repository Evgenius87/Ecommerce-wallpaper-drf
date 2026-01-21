from django.apps import AppConfig


class ReviewsConfig(AppConfig):
    """
    Configuration settings for the Products application.
    """
    default_auto_field = "django.db.models.BigAutoField"
    name = "api.v1.reviews"
