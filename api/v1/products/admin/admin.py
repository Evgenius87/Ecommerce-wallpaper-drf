from django.contrib import admin, messages
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from mptt.admin import MPTTModelAdmin
from reversion.admin import VersionAdmin
from django import forms
from django.urls import path
from django.shortcuts import render, redirect
from django.utils.text import slugify
from django.db.models import Q, Case, When, Value, BooleanField
from django.core.cache import cache


from api.v1.products.models.models import Categories
from api.v1.products.models.models import FavoriteProducts
from api.v1.products.models.models import Products
from api.v1.images.models.models import Images
from api.v1.storage.actions.upload_action import upload_file


admin.site.register(Categories, MPTTModelAdmin)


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


class ProductAdminForm(forms.ModelForm):
    """
    Custom form for Products admin to display the current image.
    """

    class Meta:
        model = Products
        fields = '__all__'
        exclude = ['article']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        instance = kwargs.get('instance')
        if instance and instance.image and hasattr(instance.image, 'url'):
            self.fields['image'].help_text = format_html(
                '<img src="{}" width="300" height="300" style="margin-top: 10px" />',
                instance.image.url
            )


class BulkImageUploadForm(forms.Form):
    """
    Form for uploading multiple images and selecting a category.
    """
    category = forms.ModelChoiceField(
        queryset=Categories.objects.all(),
        label=_("Category")
    )
    images = MultipleFileField(
        label=_("Images")
    )


@admin.register(Products)
class ProductsAdmin(VersionAdmin):
    """
    Custom admin interface for the Products model with bulk upload and view mode.
    """

    form = ProductAdminForm
    list_display = ["id", "name", "article", "category", "image_thumbnail"]
    list_display_links = ["id", "name"]
    ordering = ["id", "name"]
    search_fields = ["name", "article"]
    prepopulated_fields = {"slug": ("name",)}
    change_list_template = "admin/products/change_list.html"

    class HasColorsListFilter(admin.SimpleListFilter):
        title = 'Colors'
        parameter_name = 'has_colors'

        def lookups(self, request, model_admin):
            return (
                ('yes', 'With Colors'),
                ('no', 'Without Colors'),
            )

        def queryset(self, request, queryset):
            if self.value() == 'yes':
                return queryset.exclude(Q(colors__isnull=True) | Q(colors='') | Q(colors__exact='[]'))
            if self.value() == 'no':
                return queryset.filter(Q(colors__isnull=True) | Q(colors='') | Q(colors__exact='[]'))
            return queryset

    list_filter = ["category", HasColorsListFilter]

    def get_queryset(self, request):
        """
        Customize queryset to annotate color information
        """
        qs = super().get_queryset(request)
        qs = qs.annotate(has_colors=Case(
            When(Q(colors__isnull=True) | Q(colors='') | Q(colors__exact='[]'), then=Value(False)),
            default=Value(True),
            output_field=BooleanField()
        ))
        return qs

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('bulk-upload/', self.admin_site.admin_view(self.bulk_upload_view),
                 name='bulk_upload_products'),
        ]
        return custom_urls + urls

    def changelist_view(self, request, extra_context=None):
        """
        Customize changelist view to support grid/list view modes.
        """
        if extra_context is None:
            extra_context = {}

        if "view" in request.GET:
            view_mode = request.GET["view"]
            request.session["view_mode"] = view_mode
        else:
            view_mode = request.session.get("view_mode", "list")

        extra_context["view_mode"] = view_mode
        return super().changelist_view(request, extra_context=extra_context)

    def bulk_upload_view(self, request):
        """
        View for handling bulk image uploads for products.
        """
        if request.method == 'POST':
            form = BulkImageUploadForm(request.POST, request.FILES)
            if form.is_valid():
                category = form.cleaned_data['category']
                files = request.FILES.getlist('images')

                products_created = 0
                errors = []

                for file in files:
                    filename = file.name.rsplit('.', 1)[0]

                    name = filename.replace('_', ' ').replace('-', ' ').title()
                    slug = slugify(filename)

                    if Products.objects.filter(slug=slug).exists():
                        errors.append(f"Product with slug '{slug}' already exists. Skipping '{name}'.")
                        continue

                    try:
                        image = Images(name=f"product_{slug}")

                        file_url = upload_file(file=file)
                        image.url = file_url
                        image.type = file.content_type.split("/")[-1]
                        image.size = file.size
                        image.save()

                        product = Products(
                            name=name,
                            slug=slug,
                            image=image,
                            category=category
                        )
                        product.save()
                        products_created += 1
                    except Exception as e:
                        errors.append(f"Error creating product '{name}': {str(e)}")

                if products_created > 0:
                    messages.success(request, f"Successfully created {products_created} products.")

                for error in errors:
                    messages.error(request, error)

                cache.delete_pattern("products_*")
                return redirect('admin:products_products_changelist')

        else:
            form = BulkImageUploadForm()

        context = {
            'form': form,
            'title': _('Bulk Upload Products'),
            'opts': self.model._meta,
        }
        return render(request, 'admin/products/bulk_upload.html', context)

    @staticmethod
    def image_thumbnail(obj):
        """
        Returns an HTML img element displaying the product's image thumbnail in the list view.
        """
        if obj.image and hasattr(obj.image, "url"):
            return format_html(
                "<img src='{}' width='100' height='100' />".format(obj.image.url)
            )
        return _("No image")

    image_thumbnail.short_description = _("Image")

    def save_model(self, request, obj, form, change):
        """
        Called when a product is created or updated via admin.
        Clears relevant cache.
        """
        super().save_model(request, obj, form, change)
        cache.delete_pattern("products_*")


    def delete_model(self, request, obj):
        """
        Called when a single product is deleted via admin.
        Clears relevant cache.
        """
        super().delete_model(request, obj)
        cache.delete_pattern("products_*")


    def delete_queryset(self, request, queryset):
        """
        Called when multiple products are deleted via admin (bulk delete).
        Clears relevant cache.
        """
        super().delete_queryset(request, queryset)
        cache.delete_pattern("products_*")



@admin.register(FavoriteProducts)
class FavoriteProductsAdmin(admin.ModelAdmin):
    """
    Admin interface for the FavoriteProducts model.

    This admin class customizes how favorite products are displayed and managed in the Django admin.
    - Displays the ID, associated product, and user.
    - Allows searching by product or user.
    - Orders the list by ID, product, and user fields.

    Attributes:
        list_display (list): Fields displayed in the list view of the FavoriteProducts model.
        ordering (list): Default ordering of the favorite products list.
        search_fields (list): Fields searchable in the admin list view.
    """
    list_display = ["id", "product", "user"]
    ordering = ["id", "product", "user"]

    search_fields = []

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def get_urls(self):
        return super().get_urls()

    change_list_template = "admin/change_list.html"


