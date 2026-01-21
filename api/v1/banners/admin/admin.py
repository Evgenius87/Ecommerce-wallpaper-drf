from django.contrib import admin
from reversion.admin import VersionAdmin

from api.v1.banners.models.models import Banners


@admin.register(Banners)
class BannersAdmin(VersionAdmin):
    """
    Custom admin configuration for the Banner model.

    Attributes:
        list_display (list): Fields displayed in the admin model list view.
        ordering (list): Default ordering of Banner objects in the admin interface.
        search_fields (list): Fields searchable in the admin interface.
    """
    list_display = ["id", "title", "is_active"]  
    list_filter = ["is_active"]  
    search_fields = ["title", "subtitle"]  
    ordering = ["id"] 
