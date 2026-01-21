"""
Admin configuration for the Examples model.

This module customizes the Django admin interface for managing Examples objects.
It leverages reversion's VersionAdmin to provide version control capabilities.

Classes:
    ExamplesAdmin: Custom admin interface for the Examples model.
"""
from django.contrib import admin
from reversion.admin import VersionAdmin

from api.v1.examples.models.models import Examples
from django.contrib import admin
from reversion.admin import VersionAdmin
from django.utils.html import format_html
from django import forms
from django.urls import path
from django.core.cache import cache
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from api.v1.examples.models.models import Examples
from api.v1.images.models.models import Images
from api.v1.storage.actions.upload_action import upload_file

from django.utils.text import slugify

class MultipleFileInput(forms.ClearableFileInput):
    """
    Файловий віджет, який дозволяє завантажувати декілька файлів.
    """
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    """
    Поле для завантаження декількох файлів.
    """
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        """
        Обробка кількох файлів.
        """
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result

class BulkImageUploadForm(forms.Form):
    """
    Form for uploading multiple images.
    """
    images = MultipleFileField(
        label=_("Images")
    )



@admin.register(Examples)
class ExamplesAdmin(VersionAdmin):
    """
    Custom admin configuration for the Examples model.

    Attributes:
        list_display (list): Fields displayed in the admin model list view.
        ordering (list): Default ordering of Examples objects in the admin interface.
        search_fields (list): Fields searchable in the admin interface.
    """
    list_display = ["id", "name", "image_preview"]
    ordering = ["id", "name"]
    search_fields = ["name"]
    change_list_template = "admin/examples/change_list.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                'bulk-upload/',
                self.admin_site.admin_view(self.bulk_upload_view),
                name='examples_examples_bulk-upload'
            ),
        ]
        return custom_urls + urls

    def bulk_upload_view(self, request):
        if request.method == 'POST':
            form = BulkImageUploadForm(request.POST, request.FILES)
            if form.is_valid():
                files = request.FILES.getlist('images')

                examples_created = 0
                errors = []

                for file in files:
                    filename = file.name.rsplit('.', 1)[0]

                    # Create name from filename
                    name = filename.replace('_', ' ').replace('-', ' ').title()
                    slug = slugify(filename)

                    try:
                        # Create image object
                        image = Images(name=f"example_{slug}")

                        # Upload the file and get URL
                        file_url = upload_file(file=file)
                        image.url = file_url
                        image.type = file.content_type.split("/")[-1]
                        image.size = file.size
                        image.save()

                        # Create interior with the image reference
                        example = Examples(
                            name=name,
                            image=image,
                        )
                        example.save()
                        examples_created += 1
                    except Exception as e:
                        errors.append(f"Error creating example '{name}': {str(e)}")

                # Show result messages
                if examples_created > 0:
                    messages.success(request, f"Successfully created {examples_created} examples.")

                for error in errors:
                    messages.error(request, error)
                cache.delete_pattern("examples_*")
                return redirect('admin:exampless_examples_changelist')

        else:
            form = BulkImageUploadForm()

        context = {
            'form': form,
            'opts': self.model._meta,
            'title': _('Bulk Upload Images')
        }
        return render(request, 'admin/examples/bulk_upload.html', context)

    def image_preview(self, obj):
        """Return an HTML img tag displaying the object's image."""
        if obj.image:
            return format_html('<img src="{}" style="max-width: 100px; max-height: 100px; border-radius:5px;" />',
                               obj.image.url)
        return "No Image"

    image_preview.short_description = "Preview"

    def changelist_view(self, request, extra_context=None):
        if extra_context is None:
            extra_context = {}

        if "view" in request.GET:
            view_mode = request.GET["view"]
            request.session["view_mode"] = view_mode
        else:
            view_mode = request.session.get("view_mode", "list")

        print(f"View mode: {view_mode}")

        extra_context["view_mode"] = view_mode
        return super().changelist_view(request, extra_context=extra_context)

    def save_model(self, request, obj, form, change):
        """
        Called when a product is created or updated via admin.
        Clears relevant cache.
        """
        super().save_model(request, obj, form, change)
        cache.delete_pattern("examples_*")


    def delete_model(self, request, obj):
        """
        Called when a single product is deleted via admin.
        Clears relevant cache.
        """
        super().delete_model(request, obj)
        cache.delete_pattern("examples_*")


    def delete_queryset(self, request, queryset):
        """
        Called when multiple products are deleted via admin (bulk delete).
        Clears relevant cache.
        """
        super().delete_queryset(request, queryset)
        cache.delete_pattern("examples_*")

