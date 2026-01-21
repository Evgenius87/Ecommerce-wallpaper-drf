"""
App configuration for the PromoCodes app.

This module defines the application configuration for the `promocodes` app
in API version 1. It specifies the app's metadata, such as its name and
the default auto-generated primary key type.

Classes:
    PromocodesConfig: Configuration class for the PromoCodes app.
"""
from django.apps import AppConfig


class PromocodesConfig(AppConfig):
    """
    Configuration class for the PromoCodes application.

    Attributes:
        default_auto_field (str): Specifies the type of auto-generated field for primary keys.
        name (str): The dotted path to the application (e.g., 'api.v1.promocodes').
    """
    default_auto_field = "django.db.models.BigAutoField"
    name = "api.v1.promocodes"
