"""
App configuration for the Mailing app.

This module defines the application configuration for the `mailing` app
in API version 1. It specifies the app's metadata, such as its name and
the default auto-generated primary key type.

Classes:
    MailingConfig: Configuration class for the Mailing app.
"""
from django.apps import AppConfig


class MailingConfig(AppConfig):
    """
    Configuration class for the Mailing application.

    Attributes:
        default_auto_field (str): Specifies the type of auto-generated field for primary keys.
        name (str): The dotted path to the application (e.g., 'api.v1.mailing').
    """
    default_auto_field = "django.db.models.BigAutoField"
    name = "api.v1.mailing"
