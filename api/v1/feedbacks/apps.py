"""
App configuration for the feedbacks module.

This module defines the application configuration for the `feedbacks` app
in the API version 1. It includes metadata for the app such as its name
and default auto-generated primary key type.

Classes:
    FeedbacksConfig: Configuration class for the feedbacks app.
"""
from django.apps import AppConfig


class FeedbacksConfig(AppConfig):
    """
    Configuration class for the feedbacks application.

    Attributes:
        default_auto_field (str): Specifies the type of auto-generated field for primary keys.
        name (str): The dotted path to the application (e.g., 'api.v1.feedbacks').
    """
    
    default_auto_field = "django.db.models.BigAutoField"
    name = "api.v1.feedbacks"
