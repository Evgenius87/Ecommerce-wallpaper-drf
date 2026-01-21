"""App configuration for the Orders module in the ArtDealer project.

This module configures the Orders application, specifying its name and default 
auto field settings.

Classes:
    - OrdersConfig: Configuration class for the Orders application.

Attributes:
    - default_auto_field (str): Specifies the default primary key field type for models.
    - name (str): The full Python path to the application.

Example Usage:
    Ensure the Orders app is included in the Django settings:

    INSTALLED_APPS = [
        ...
        'api.v1.orders',
        ...
    ]
"""
from django.apps import AppConfig


class OrdersConfig(AppConfig):
    """
    Configuration settings for the Orders app.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "api.v1.orders"
