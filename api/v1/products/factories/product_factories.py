"""Factory classes for generating test data for the Products module in the ArtDealer project.

This module provides factory classes to create instances of product-related models, 
including categories, products, favorite products, and order items for testing purposes.

Factories:
    - CategoryFactory: Generates test instances of the Categories model.
    - ProductFactory: Generates test instances of the Products model.
    - FavoriteProductFactory: Generates test instances of the FavoriteProducts model.
    - OrderItemFactory: Generates test instances of the OrderItem model.

Example Usage:
    # Create a single product instance
    product = ProductFactory()

    # Create multiple categories
    categories = CategoryFactory.create_batch(5)

    # Create a favorite product linked to a user
    favorite = FavoriteProductFactory()

"""

from datetime import datetime

import factory

from api.v1.orders.models.models import OrderItem
from api.v1.products.models.models import Products, FavoriteProducts, Categories
from api.v1.images.factories.image_factories import ImageFactory


class CategoryFactory(factory.django.DjangoModelFactory):
    """
    Factory for generating Category instances for testing.
    """

    class Meta:
        model = Categories

    name = factory.Sequence(lambda n: f"Category {n}")
    parent = None


class ProductFactory(factory.django.DjangoModelFactory):
    """
    Factory for generating Product instances for testing.
    """

    class Meta:
        model = Products

    name = factory.Sequence(lambda n: f"Product {n}")
    slug = factory.LazyAttribute(lambda obj: f"{obj.name}".replace(" ", "-").lower())
    article = str(factory.Faker('pyint', min_value=1000001, max_value=9999999))
    image = factory.SubFactory(ImageFactory)
    created_at = factory.LazyFunction(datetime.now)
    is_top = False
    category = factory.SubFactory(CategoryFactory)
    colors = [Products.ProductsColor.RED, Products.ProductsColor.BLUE]


class FavoriteProductFactory(factory.django.DjangoModelFactory):
    """
    Factory for generating FavoriteProduct instances for testing.
    """

    class Meta:
        model = FavoriteProducts

    user = factory.SubFactory("django.contrib.auth.models.User")
    product = factory.SubFactory(ProductFactory)


class OrderItemFactory(factory.django.DjangoModelFactory):
    """
    Factory for generating OrderItem instances for testing.
    """

    class Meta:
        model = OrderItem

    product_fk = factory.SubFactory(ProductFactory)