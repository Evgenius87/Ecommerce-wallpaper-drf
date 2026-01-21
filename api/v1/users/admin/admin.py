from django.contrib import admin
from django.contrib.auth.forms import AuthenticationForm
from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from api.v1.users.models.models import ManagerModel, User


# Custom authentication form (uses either email or username for authentication)
class CustomAdminAuthenticationForm(AuthenticationForm):
    """
    Custom form for logging into the admin panel using either the username or email field.
    
    By default, Django's admin panel login form requires the username field. This custom form 
    modifies the login process so that users can log in with either their username or email 
    address.

    Attributes:
        username (forms.CharField): A form field for entering the username (or email) during login.
    """

    username = forms.CharField(
        label=_("Username"), widget=forms.TextInput(attrs={"autofocus": True})
    )


# Register the custom UserAdmin for the User model
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom UserAdmin for managing User objects in the Django Admin interface.
    
    This class customizes the display and functionality of the User model within the Django admin 
    panel, allowing for easier management of users. It includes customizing the list display, 
    fieldsets, and searching capabilities.

    Attributes:
        list_display (list): Specifies the fields to display in the user list view.
        ordering (list): Defines the default ordering of users in the list view.
        list_filter (list): Allows filtering users by date_joined and last_login.
        search_fields (list): Specifies which fields can be searched in the admin interface.
        fieldsets (tuple): Configures the fields to display in the user edit form.
        add_fieldsets (tuple): Configures the fields for the add user form.
    """

    list_display = [
        "id",
        "username",  # Displaying username
        "email",
        "is_staff",
        "is_superuser",
        "date_joined",
        "last_login",
    ]
    ordering = ["id", "date_joined", "last_login"]
    list_filter = ["date_joined", "last_login"]
    search_fields = ["username", "email"]  # Search by both username and email

    # Set the fieldsets to customize the admin form
    fieldsets = (
        (None, {"fields": ("username", "email", "password")}),  # Include username
        (
            "Personal info",
            {"fields": ("first_name", "last_name", "phone")},
        ),  # Add phone
        (
            "Permissions",
            {"fields": ("is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    # Custom fieldsets for adding a new user
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "email",
                    "password1",
                    "password2",
                ),  # Include username
            },
        ),
    )

    # Customize get_fieldsets to ensure both username and email are included
    def get_fieldsets(self, request, obj=None):
        if not obj:
            return self.add_fieldsets
        return super().get_fieldsets(request, obj)


# Register the ManagerModel admin
@admin.register(ManagerModel)
class ManagerManagerAdmin(admin.ModelAdmin):
    """
    Custom admin configuration for managing ManagerModel objects in the Django Admin interface.
    
    This admin interface customizes the way ManagerModel objects are listed and allows the 
    manager to be activated or deactivated directly in the admin panel.

    Attributes:
        list_editable (list): Specifies which fields can be edited directly from the list view.
        list_display (list): Specifies the fields to display in the manager list view.
        ordering (list): Defines the default ordering of managers in the list view.
        list_filter (list): Allows filtering managers based on active status.
        search_fields (list): Specifies which fields can be searched in the admin interface.
    """
     
    list_editable = ["is_active"]
    list_display = ["id", "manager_email", "manager_name", "is_active"]
    ordering = ["id"]
    list_filter = ["is_active"]
    search_fields = ["manager_email", "manager_name"]


# Set the custom admin login form to use either email or username for login
admin.site.login_form = CustomAdminAuthenticationForm
