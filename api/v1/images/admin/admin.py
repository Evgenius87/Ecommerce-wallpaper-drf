"""
Admin configuration for the Imge model.

This module customizes the Django admin interface for managing Images objects.
It leverages reversion's VersionAdmin to provide version control capabilities.

Classes:
    ImagesAdmin: Custom admin interface for the Images model.
"""
from django.contrib import admin

from api.v1.images.models import Images
from api.v1.images.forms import ImageUploadForm
from api.v1.storage.actions.upload_action import upload_file
from api.v1.storage.actions.delete_action import delete_file


@admin.register(Images)
class ImagesAdmin(admin.ModelAdmin):
    """
    Custom admin configuration for the Images model.

    Attributes:
        list_display (list): Fields displayed in the admin model list view.
        ordering (list): Default ordering of Images objects in the admin interface.
        search_fields (list): Fields searchable in the admin interface.
    """
    form = ImageUploadForm
    list_display = ["id", "name", "uploaded_at"]
    list_display_links = ["id", "name"]
    ordering = ["id", "name"]
    search_fields = ["name", "uploaded_at"]

    def get_fields(self, request, obj=None):
        """
        Defines the fields that are displayed when an object is created.
        """
        if obj is None:
            return ["name", "file"]
        return super().get_fields(request, obj)

    def get_fieldsets(self, request, obj=None):
        """
        Defines the fields that are displayed when editing an object.
        """
        if obj is None:
            return [(None, {"fields": ["name", "file"]})]
        return [
            (None, {"fields": ["name", "url", "type", "size"]}),
        ]

    def save_model(self, request, obj, form, change):
        """
        Override the save_model method to handle file upload and field population.
        """
        file = form.cleaned_data.get("file")

        file_url = upload_file(file=file)
        mime_type = file.content_type
        file_extension = mime_type.split("/")[-1] 

        obj.url = file_url
        obj.type = file_extension
        obj.size = file.size

        super().save_model(request, obj, form, change)

    def delete_model(self, request, obj):
        """
        Override the delete_model method to delete the file from Supabase Storage.
        """
        delete_file(obj=obj)
        super().delete_model(request, obj)
