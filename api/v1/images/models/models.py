from django.db import models


class Images(models.Model):
    """
    Model representing an image object.

    Attributes:
        name (CharField): Name of the image, limited to 50 characters, must be unique.
        type (CharField): Optional type or category of the image, up to 150 characters.
        url (URLField): URL where the image is stored, up to 500 characters.
        size (BigIntegerField): Optional field storing the image size in bytes.
        uploaded_at (DateTimeField): Timestamp of when the image was uploaded, set automatically.
        updated_at (DateTimeField): Timestamp of when the image was last updated, set automatically.
    """

    name = models.CharField(max_length=50, unique=True, verbose_name="Image name")
    type = models.CharField(max_length=150, blank=True, verbose_name="Image type")
    url = models.URLField(max_length=500, verbose_name="Image URL")
    size = models.BigIntegerField(blank=True, null=True, verbose_name="Image size (bytes)")
    uploaded_at = models.DateTimeField(auto_now_add=True, blank=True, null=True, verbose_name="Upload timestamp")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Last update timestamp")

    class Meta:
        verbose_name = "Image"
        verbose_name_plural = "Images"


    def __str__(self):
        return self.name
