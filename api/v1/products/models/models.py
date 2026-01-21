"""Models for the Products module in the ArtDealer project.

This module defines models for product management, including categories, product details, 
and user favorite products. The models handle relationships, constraints, and provide utility 
methods for working with product data.

Models:
    - Categories: Represents hierarchical product categories with a parent-child relationship.
    - Products: Stores product details such as name, slug, colors, and category.
    - FavoriteProducts: Represents user favorite products with uniqueness constraints.

Example Usage:
    # Creating a new product
    category = Categories.objects.create(name="Wall Art")
    product = Products.objects.create(name="Modern Art", category=category)
    print(product.article)  # SKU generated if not provided

    # Retrieving favorite products for a user
    favorites = FavoriteProducts.objects.filter(user=user)
"""
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from mptt.models import MPTTModel, TreeForeignKey
from multiselectfield import MultiSelectField

from api.v1.products.services.product_services import generate_sku
from api.v1.images.models import Images


class Categories(MPTTModel):
    """
    Model representing hierarchical product categories.
    """

    name = models.CharField(
        max_length=50, unique=True, verbose_name=_("category__name")
    )
    parent = TreeForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="children"
    )

    class MPTTMeta:
        order_insertion_by = ["name"]

    def __str__(self):
        return f"{self.name}"

    def clean(self):
        """
        Validate the maximum category tree depth to ensure correct hierarchy levels.
        """
        max_depth = 2
        if self.parent:
            depth = self.parent.level + 1
            if depth > max_depth:
                raise ValidationError({"parent": f"Maximum depth is {max_depth}"})


class Products(models.Model):
    """
    Model representing product details including name, image, colors, and category.
    """

    class ProductsColor(models.TextChoices):
        """
        Enum for product color choices.
        """
        BLACK = "#000000", _("Black")
        GRAY = "#808080", _("Gray")
        WHITE = "#FFFFFF", _("White")
        RED = "#FF0000", _("Red")
        ORANGE = "#FFA500", _("Orange")
        YELLOW = "#FFFF00", _("Yellow")
        BROWN = "#471818", _("Brown")
        GREEN = "#008000", _("Green")
        BLUE = "#0000FF", _("Blue")
        LIGHT_BLUE = "#ADD8E6", _("Light blue")
        PURPLE = "#800080", _("Purple")
        PINK = "#FFC0CB", _("Pink")

    name = models.CharField(
        max_length=250, blank=False, verbose_name=_("product__name")
    )
    slug = models.SlugField(
        max_length=250, unique=True, verbose_name=_("product__slug")
    )
    article = models.CharField(
        max_length=250, blank=True, verbose_name=_("product__article")
    )
    image = models.OneToOneField(
        Images,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_("product__image")
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name=_("product__created_at")
    )
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name=_("product__updated_at")
    )
    category = models.ForeignKey(
        Categories, on_delete=models.CASCADE,
    )
    colors = MultiSelectField(
        max_length=100,
        choices=ProductsColor.choices,
        verbose_name=_("product__colors"),
        blank=True,
        null=True,
    )
    is_top = models.BooleanField(default=False, verbose_name=_("product__is_top"))

    class Meta:
        verbose_name = _("Product")
        verbose_name_plural = _("Products")
        ordering = ["id"]

    def __str__(self):
        return f"{self.name}"

    def save(self, force_insert=False, force_update=False, using=None, update_fields=None):
        """
        Auto-generate SKU if the product article is not provided.
        """
        needs_article = self.article is None or (isinstance(self.article, str) and not self.article.strip())

        if needs_article:
            if self.id is None:
                super().save(force_insert, force_update, using, update_fields)
                self.article = generate_sku(category_id=self.category.id, product_id=self.id)
                super().save(force_update=True, using=using)
            else:
                self.article = generate_sku(category_id=self.category.id, product_id=self.id)
                super().save(force_insert, force_update, using, update_fields)
        else:
            super().save(force_insert, force_update, using, update_fields)

    def get_absolute_url(self):
        """Generate the product detail page URL.

        Returns:
            str: URL for product detail page.
        """
        return reverse("product_view", kwargs={"slug": self.slug})

    @classmethod
    def get_additional_top_products(cls, existing_product_ids: list, limit: int):
        """Get additional top products excluding the provided product IDs.

        Args:
            existing_product_ids (list): A list of existing product IDs to exclude.
            limit (int): The maximum number of additional products to return.

        Returns:
            list: A list of additional top product IDs.
        """
        additional_top_products = cls.objects.filter(is_top=True).exclude(
            id__in=existing_product_ids
        )
        additional_product_ids = list(
            additional_top_products.values_list("id", flat=True)[:limit]
        )
        return additional_product_ids

    @classmethod
    def filter_by_product_ids(cls, product_ids: list):
        """Filter products based on a list of product IDs.

        Args:
            product_ids (list): List of product IDs to filter.

        Returns:
            QuerySet: A queryset of filtered products.
        """
        return cls.objects.filter(id__in=product_ids)


class FavoriteProducts(models.Model):
    """
    Model for storing user favorite products.
    """

    user = models.ForeignKey("users.User", null=False, on_delete=models.CASCADE)
    product = models.ForeignKey(Products, null=False, on_delete=models.CASCADE)

    class Meta:
        ordering = ['-id']
        db_table = "favorite_products"
        verbose_name_plural = "Favorite products"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "product"], name="unique_favorite_product"
            )
        ]

    def __str__(self):
        return f"{self.id} - {self.user} - {self.product}"
