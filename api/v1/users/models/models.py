from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _

from api.v1.products.models.models import Products


class UserManager(BaseUserManager):
    """
    Custom manager for the User model where either email or username
    can be used for authentication.
    """

    def create_user(self, username, email=None, password=None, **extra_fields):
        """
        Create and return a regular user with the given username, email, and password.

        Args:
            username (str): The user's username.
            email (str): The user's email (optional).
            password (str): The user's password.
            **extra_fields: Additional fields for the user.

        Returns:
            User: The created user instance.

        Raises:
            ValueError: If the username is not provided.
        """
        if not username:
            raise ValueError("The Username field must be set")

        # Optional email field for non-required email use cases
        email = self.normalize_email(email) if email else None

        # Ensure is_staff and is_superuser are set to False for regular users
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)

        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        """
        Create and return a superuser with the given username, email, and password.

        Superuser will have is_staff and is_superuser set to True.

        Args:
            username (str): The superuser's username.
            email (str): The superuser's email (optional).
            password (str): The superuser's password.
            **extra_fields: Additional fields for the superuser.

        Returns:
            User: The created superuser instance.

        Raises:
            ValueError: If is_staff or is_superuser are not set to True.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(username, email, password, **extra_fields)


class User(AbstractUser):
    """
    Custom user model that includes both username and email fields.
    Email is optional, but username remains the unique identifier for authentication.
    """

    email = models.EmailField(
        unique=False, blank=True, null=True, verbose_name=_("user__email")
    )
    phone = models.CharField(max_length=20, null=True, blank=True, verbose_name=_("user__phone"))
    auth0_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        db_index=True,
        verbose_name=_("user__auth0_id"),
    )
    favorite_products = models.ManyToManyField(
        Products, through="products.FavoriteProducts"
    )

    # Use the custom manager for the User model
    objects = UserManager()

    class Meta:
        db_table = "users"
        verbose_name = _("User")
        verbose_name_plural = _("Users")

    def save(self, *args, **kwargs):
        """
        Override the save method to ensure that the password is hashed
        before saving if it is not already hashed.
        """
        if self.password and not self.password.startswith("pbkdf2_"):
            self.set_password(self.password)
        super().save(*args, **kwargs)

    def __str__(self):
        """
        Return the string representation of the user, which is the username.
        """
        return self.username


class ManagerModel(models.Model):
    """
    Model for storing information about managers, including their email,
    name, and whether they are active or not.
    """

    manager_email = models.EmailField(unique=True, verbose_name=_("manager__email"))
    manager_name = models.CharField(max_length=100, verbose_name=_("manager__name"))
    is_active = models.BooleanField(default=True, verbose_name=_("manager__is_active"))

    def __str__(self):
        """
        Return the string representation of the manager, which is a combination
        of their email and name.
        """
        return f"{self.manager_email} - {self.manager_name}"

    @classmethod
    def get_active_managers_emails(cls):
        """
        Class method to return the email addresses of all active managers.

        Returns:
            QuerySet: A queryset containing the email addresses of active managers.
        """
        return cls.objects.filter(is_active=True).values_list(
            "manager_email", flat=True
        )
