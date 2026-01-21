from django import forms

from api.v1.images.models import Images


class ImageUploadForm(forms.ModelForm):
    """
    Custom form for uploading images in the admin interface.
    """
    file = forms.FileField(label="Upload Image", required=True)

    class Meta:
        model = Images
        fields = ["name", "file"]
