from django.contrib import admin
from django.urls import reverse
from django.core.cache import cache
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from reversion.admin import VersionAdmin

from api.v1.textures.models.models import GluePrice, Textures, Varnish



CANCEL_BUTTON_URL = 'textures/templates/admin/change_form.html'

@admin.register(Textures)
class TexturesAdmin(VersionAdmin):
    """
    Admin interface configuration for the 'Textures' model.

    This class customizes the Django admin interface for managing 'Textures' instances. It defines
    which fields are displayed in the list view, how the image is displayed as a thumbnail, and the
    search fields. It also customizes the change form to display the image preview when editing a texture.

    Attributes:
        list_display (list): Defines the columns to display in the list view, such as 'id', 'name', and 'image_thumbnail'.
        list_display_links (list): Specifies which columns in the list view should be clickable and link to the change form.
        search_fields (list): Defines which fields can be searched in the admin interface.
        ordering (list): Specifies the default ordering of the entries in the list view.
        prepopulated_fields (dict): Defines fields that should be auto-filled based on other fields (slug is auto-filled from 'name').

    Methods:
        image_thumbnail (method): Returns a HTML-formatted image thumbnail for displaying images in the list view.
        render_change_form (method): Customizes the form rendering to show a larger image preview in the change form.
    """

    list_display = ["id", "name", "slug", "image_thumbnail"]
    list_display_links = ["id", "name"]
    search_fields = [
        "id",
        "name",
        "is_varnish_coating",
    ]
    ordering = [
        "id",
        "name",
        "is_varnish_coating",
    ]
    prepopulated_fields = {"slug": ("name",)}

    @staticmethod
    def image_thumbnail(obj):
        """
        Returns an HTML image thumbnail to be displayed in the list view.

        Args:
            obj (Textures): The 'Textures' model instance.

        Returns:
            str: HTML-formatted image tag with the image URL and size restrictions.
        """
        if obj.image and hasattr(obj.image, "url"):
            return format_html(
                "<img src='{}' width='100' height='100' />".format(obj.image.url)
            )
        return _("No image")

    image_thumbnail.short_description = _("Image")

    def render_change_form(self, request, context, *args, **kwargs):
        """
        Customizes the change form to display the image preview for 'Textures' when editing.

        Args:
            request (HttpRequest): The HTTP request object.
            context (dict): The context dictionary for rendering the change form.
            *args: Variable length argument list for additional parameters.
            **kwargs: Keyword arguments for additional parameters.

        Returns:
            HttpResponse: The response after rendering the change form.
        """
        if context["original"] and context["original"].image:
            image_url = context["original"].image.url
            context["adminform"].form.fields["image"].help_text = mark_safe(
                f"<img src={image_url} width='400'/>"
            )
        return super().render_change_form(request, context, *args, **kwargs)

    def save_model(self, request, obj, form, change):
        """
        Called when a product is created or updated via admin.
        Clears relevant cache.
        """
        super().save_model(request, obj, form, change)
        cache.delete_pattern("textures_*")


    def delete_model(self, request, obj):
        """
        Called when a single product is deleted via admin.
        Clears relevant cache.
        """
        super().delete_model(request, obj)
        cache.delete_pattern("textures_*")


    def delete_queryset(self, request, queryset):
        """
        Called when multiple products are deleted via admin (bulk delete).
        Clears relevant cache.
        """
        super().delete_queryset(request, queryset)
        cache.delete_pattern("textures_*")



@admin.register(GluePrice)
class GluePriceAdmin(VersionAdmin):
    """
    Admin interface configuration for the 'GluePrice' model.

    This class customizes the Django admin interface for managing 'GluePrice' instances, specifically
    how the glue price information (area range and price) is displayed and ordered in the admin list view.

    Attributes:
        list_display (list): Defines the columns to display in the list view, such as 'id', 'area_from', 'area_to', and 'price'.
        ordering (list): Specifies the default ordering of the entries in the list view by 'id'.
    """

    list_display = [
        "id",
        "area_from",
        "area_to",
        "price",
    ]
    ordering = ["id"]


@admin.register(Varnish)
class VarnishAdmin(VersionAdmin):
    """
        Admin interface configuration for the 'Varnish' model.

        This class customizes the Django admin interface for managing 'Varnish' instances. It restricts adding more than one instance,
        customizes the change form to include a cancel button, and hides unnecessary save buttons.

        Attributes:
            list_display (list): Defines the columns to display in the list view, such as 'id', 'retail_price', and 'discount_price'.
            ordering (list): Specifies the default ordering of the entries in the list view by 'id'.

        Methods:
            has_add_permission (method): Prevents adding more than one varnish instance.
            change_view (method): Customizes the change form to include a cancel button.
            render_change_form (method): Hides unnecessary save buttons in the change form.
        """

    list_display = [
        "id",
        "retail_price",
        "discount_price"
    ]
    ordering = ["id"]

    def has_add_permission(self, request):
        """
            Prevents adding more than one varnish instance.

            Args:
                request (HttpRequest): The HTTP request object.

            Returns:
                bool: False if a varnish instance already exists, True otherwise.
            """
        return not Varnish.objects.exists()

    def change_view(self, request, object_id, form_url=CANCEL_BUTTON_URL, extra_context=None):
        """
            Customizes the change form to include a cancel button.

            Args:
                request (HttpRequest): The HTTP request object.
                object_id (str): The ID of the object being edited.
                form_url (str): URL for the form template.
                extra_context (dict, optional): Additional context data.

            Returns:
                HttpResponse: The response after rendering the change form.
            """
        if extra_context is None:
            extra_context = {}

        extra_context["cancel_url"] = reverse("admin:textures_varnish_changelist")
        return super().change_view(request, object_id, extra_context=extra_context)

    def render_change_form(self, request, context, *args, **kwargs):
        """
            Hides unnecessary save buttons in the change form.

            Args:
                request (HttpRequest): The HTTP request object.
                context (dict): The context dictionary for rendering the change form.
                *args: Variable length argument list for additional parameters.
                **kwargs: Keyword arguments for additional parameters.

            Returns:
                HttpResponse: The response after rendering the change form.
            """
        context.update({
            "show_save_and_continue": False,
            "show_save_and_add_another": False,
        })
        return super().render_change_form(request, context, *args, **kwargs)