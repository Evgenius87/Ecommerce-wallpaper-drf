from django.db import models
from django.utils.translation import gettext_lazy as _

from api.v1.images.models import Images


class Examples(models.Model):
    """
    Model representing an example image object.

    Attributes:
        name (CharField): Name of the interior, limited to 50 characters.
        image (ImageField): Optional image for the interior. Images are uploaded to the 'interiors/' folder.
    """
    name = models.CharField(
        max_length=50, blank=False, verbose_name=_("examples__name")
    )
    image = models.OneToOneField(
        Images,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_("examples__image"),
    )

    class Meta:
        db_table = "examples"
        verbose_name = _("Example")
        verbose_name_plural = _("Examples")

    def __str__(self,):
        """
        String representation of the Examples model, returning the ID and name.
        """
        return f"{self.id} - {self.name}"
