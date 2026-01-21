from django.db import models
from django.utils.translation import gettext_lazy as _

from api.v1.images.models import Images

class Banners(models.Model):
    """
    Model representing homepage banners.
    """

    title = models.CharField(
        max_length=255,
        verbose_name=_("Banner Title"),
        help_text=_("The main title of the banner."),
    )
    subtitle = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name=_("Banner Subtitle"),
        help_text=_("An optional subtitle for the banner."),
    )
    image = models.OneToOneField(
        Images,
        on_delete=models.CASCADE,
        related_name="banner",
        verbose_name=_("Banner Image"),
        help_text=_("Select an image for the banner."),
    )
    link = models.URLField(
        blank=True,
        null=True,
        verbose_name=_("banner__link")
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Is Active"),
        help_text=_("Only active banners will be displayed."),
    )

    class Meta:
        db_table = "banners"
        verbose_name = _("Banner")
        verbose_name_plural = _("Banners")

    def __str__(self):
        return f"{self.title}"
