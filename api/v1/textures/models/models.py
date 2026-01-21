from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _

from api.v1.images.models import Images


class Textures(models.Model):
    """
    Model representing a texture.

    This model stores information about textures available in the system, including
    the texture's name, image, description, price information (both standard and premium),
    and whether it includes a varnish coating.

    Attributes:
        name (str): The name of the texture.
        slug (str): A unique slug for the texture.
        image (ImageField): An optional image associated with the texture.
        description (str): An optional description of the texture.
        is_varnish_coating (bool): Whether the texture includes a varnish coating.
        standard_price (Decimal): The regular price of the texture.
        premium_price (Decimal): The price for the premium version of the texture.
        standard_price_with_discount (Decimal): The regular price of the texture after any discounts.
        premium_price_with_discount (Decimal): The premium price of the texture after any discounts.
        varnish_price (Decimal): The price for adding varnish to the texture.
        varnish_price_with_discount (Decimal): The price for adding varnish to the texture after any discounts.

    Meta:
        db_table (str): The name of the database table for the model.
        verbose_name (str): The human-readable singular name of the model.
        verbose_name_plural (str): The human-readable plural name of the model.
    """

    name = models.CharField(
        max_length=100,
        blank=False,
        null=False,
        unique=True,
        verbose_name=_("texture__name"),
    )
    slug = models.SlugField(
        max_length=100, unique=True, verbose_name=_("texture__slug")
    )
    image = models.OneToOneField(
        Images, 
        on_delete=models.CASCADE ,
        null=True, 
        blank=True, 
        verbose_name=_("texture__image")
    )
    description = models.TextField(
        blank=True, null=True, verbose_name=_("texture__description")
    )
    is_varnish_coating = models.BooleanField(
        default=False,
        blank=False,
        null=False,
        verbose_name=_("texture__is_varnish_coating"),
    )
    standard_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("texture__standard_price"),
        default=0,
    )
    premium_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("texture__premium_price"),
        default=0,
    )
    standard_price_with_discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_("texture__standard_price_with_discount"),
    )
    premium_price_with_discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_("texture__premium_price_with_discount"),
    )

    class Meta:
        verbose_name = _("Texture")
        verbose_name_plural = _("Textures")

    def __str__(self):
        """
        String representation of the Texture instance.

        Returns:
            str: A string representation of the texture, including its ID, name, and slug.
        """
        return f"{self.id} - {self.name} - {self.slug}"


class GluePrice(models.Model):
    """
    Model representing the price of glue based on area size.

    This model stores the price of glue for a given area range, from a minimum area (`area_from`)
    to a maximum area (`area_to`).

    Attributes:
        area_from (int): The minimum area (in square meters) for which the glue price applies.
        area_to (int): The maximum area (in square meters) for which the glue price applies.
        price (Decimal): The price of glue for the given area range.

    Meta:
        db_table (str): The name of the database table for the model.
        verbose_name (str): The human-readable singular name of the model.
        verbose_name_plural (str): The human-readable plural name of the model.
    """

    area_from = models.PositiveSmallIntegerField(
        verbose_name=_("glue_price__area_from")
    )
    area_to = models.PositiveSmallIntegerField(verbose_name=_("glue_price__area_to"))
    price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name=_("glue_price__price")
    )

    class Meta:
        db_table = "textures_glue_prices"
        verbose_name = _("Glue price")
        verbose_name_plural = _("Glue prices")

    def __str__(self):
        """
        String representation of the GluePrice instance.

        Returns:
            str: A string representation of the glue price, including the area range and the price.
        """
        return f"{self.id}: from {self.area_from} to {self.area_to} m2 - {self.price}"


class Varnish(models.Model):
    """
        Model representing varnish pricing.

        This model stores the retail and discount prices per square meter for varnish.
        Only one instance of this model can exist in the database.

        Attributes:
            retail_price (DecimalField): The standard price per m² of varnish.
            discount_price (DecimalField): The discounted price per m² of varnish (optional).

        Meta:
            db_table (str): Custom database table name for varnish pricing.
            verbose_name (str): Human-readable singular name for the model in the admin panel.
            verbose_name_plural (str): Human-readable plural name for the model in the admin panel.

        Methods:
            __str__(): Returns a string representation of the varnish instance.
            save(): Ensures only one instance of Varnish can exist in the database.

        Raises:
            ValidationError: If a second instance of Varnish is attempted to be created.
        """

    retail_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="retail_price_per_m²",
        default=0
    )
    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="discount_price_per_m²",
        blank=True,
        null=True,
    )

    class Meta:
        db_table = "textures_varnish_prices"
        verbose_name = _("Varnish")
        verbose_name_plural = _("Varnishes")

    def __str__(self):
        """
            Returns a string representation of the varnish instance.
            Format:
                "<id>: retail price per m² - <retail_price>, discount price per m² - <discount_price>"
            Example:
                "1: retail price per m² - 200.00, discount price per m² - 100.00"
            """
        return f"{self.id}: retail price per m² - {self.retail_price}, discount price per m² - {self.discount_price}"

    def save(self, *args, **kwargs):
        """
            Ensures that only one instance of Varnish can exist in the database.
            If an instance already exists and a new one is being created, a ValidationError is raised.
        """
        if Varnish.objects.exists() and not self.pk:
            raise ValidationError("Only one instance of Varnish can be created.")
        super().save(*args, **kwargs)