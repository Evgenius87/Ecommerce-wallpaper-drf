"""
App configuration for the Interiors app.

This module defines the application configuration for the `interiors` app
in API version 1. It specifies the app's metadata, such as its name and
the default auto-generated primary key type.

Classes:
    InteriorsConfig: Configuration class for the Interiors app.
"""
from django.apps import AppConfig


class InteriorsConfig(AppConfig):
    """
    Configuration class for the Interiors application.

    Attributes:
        default_auto_field (str): Specifies the type of auto-generated field for primary keys.
        name (str): The dotted path to the application (e.g., 'api.v1.interiors').
    """
    default_auto_field = "django.db.models.BigAutoField"
    name = "api.v1.interiors"
