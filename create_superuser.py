import django
from django.contrib.auth import get_user_model
import os
import sys


def create_super_user_if_not_exists():
    """Create superuser if not exists"""

    print("Checking for superuser existence...", file=sys.stdout)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()  # Load Django and its applications
    User = get_user_model()

    # Use username for superuser creation
    super_user_username = os.environ.get("SUPER_USER_NAME")
    if (
        super_user_username
        and not User.objects.filter(username=super_user_username).exists()
    ):
        print("Superuser does not exist, creating...", file=sys.stdout)
        super_user_password = os.environ.get("SUPER_USER_PASSWORD")
        if super_user_password:
            try:
                User.objects.create_superuser(
                    username=super_user_username, password=super_user_password
                )
            except Exception as e:
                print(
                    f"An error occurred while creating the superuser: {e}",
                    file=sys.stderr,
                )
                return  # Exit the function to prevent further execution
            else:
                print("Superuser created successfully.", file=sys.stdout)
    else:
        print("Superuser already exists.", file=sys.stdout)


if __name__ == "__main__":
    create_super_user_if_not_exists()
