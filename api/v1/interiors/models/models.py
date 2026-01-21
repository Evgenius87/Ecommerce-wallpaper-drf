from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from api.v1.images.models import Images


class Interiors(models.Model):
    """
    Model representing an interior object.

    Attributes:
        name (CharField): Name of the interior, limited to 50 characters.
        image (ImageField): Optional image for the interior. Images are uploaded to the 'interiors/' folder.

    """

    name = models.CharField(
        max_length=50, blank=False, verbose_name=_("interiors__name")
    )
    image = models.OneToOneField(
        Images, 
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_("interiors__image"),
    )

    def get_admin_url(self):
        return reverse("admin:%s_%s_change" % (self._meta.app_label, self._meta.model_name), args=[self.pk])

    class Meta:
        db_table = "interiors"
        verbose_name = _("Interior")
        verbose_name_plural = _("Interiors")

    def __str__(self,):
        """
        String representation of the Interiors model, returning the ID and name.
        """
        return f"{self.id} - {self.name}"
    
# class InteriorImage(models.Model):
#     name = models.CharField(max_length=255, unique=True) 
#     image = models.ImageField(upload_to="interiors/")  

#     def __str__(self):
#         return self.name
