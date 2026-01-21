"""App configuration for the Products module in the ArtDealer project.

This module contains the configuration for the 'products' application, 
which handles product-related operations such as categories, favorite products, 
and product listings.

Classes:
    - ProductsConfig: Configuration class for the Products app.

Attributes:
    - default_auto_field (str): Specifies the default primary key field type for models.
    - name (str): The full Python path to the application.

Example Usage:
    Ensure the Products app is included in the Django settings:

    INSTALLED_APPS = [
        ...
        'api.v1.products',
        ...
    ]
"""
from django.apps import AppConfig


class ProductsConfig(AppConfig):
    """
    Configuration settings for the Products application.
    """
    default_auto_field = "django.db.models.BigAutoField"
    name = "api.v1.products"
