from django.contrib import admin
from reversion.admin import VersionAdmin

from api.v1.blog.models.models import Blog, Tag, BlogCategory
from django_summernote.admin import SummernoteModelAdmin


@admin.register(Blog)
class BlogAdmin(SummernoteModelAdmin, VersionAdmin):
    """
    Admin class for the Blog model. Provides display and management of blog posts
    in the Django admin interface.

    Attributes:
        list_display (list): Fields to be displayed in the blog post list view.
        list_filter (list): Fields available for filtering blog posts in the admin.
        ordering (list): Fields to order blog posts in the admin.
        search_fields (list): Fields to search blog posts in the admin.
    """
    summernote_fields = ('content',)
    list_display = ["id", "title"]
    list_filter = ["is_published", "tags"]
    ordering = ["id", "title"]
    search_fields = ["title"]

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """
    Admin class for the Tag model. Provides display and management of tags
    in the Django admin interface.

    Attributes:
        list_display (list): Fields to be displayed in the tag list view.
        search_fields (list): Fields to search tags in the admin.
    """
    list_display = ["id", "name"]
    search_fields = ["name"]

@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    """
    Admin class for the BlogCategory model. Provides display and management of tags
    in the Django admin interface.

    Attributes:
        list_display (list): Fields to be displayed in the tag list view.
        search_fields (list): Fields to search tags in the admin.
    """
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
