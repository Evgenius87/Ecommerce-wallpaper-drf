from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class UserUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating user's phone number, first name, and last name.

    This serializer is used to validate and update the phone number,
    first name, and last name of the authenticated user.
    All fields are optional and can be updated independently.
    """

    class Meta:
        model = User
        fields = ['phone', 'first_name', 'last_name']

    def validate_phone(self, value):
        """
        Validate the phone number format.

        Args:
            value (str): The phone number to validate.

        Returns:
            str: The validated phone number.

        Raises:
            serializers.ValidationError: If the phone number format is invalid.
        """
        if value and not value.strip():
            raise serializers.ValidationError("Phone number cannot be empty.")
        return value

    def validate_first_name(self, value):
        """
        Validate the first name.

        Args:
            value (str): The first name to validate.

        Returns:
            str: The validated first name.

        Raises:
            serializers.ValidationError: If the first name is invalid.
        """
        if value and not value.strip():
            raise serializers.ValidationError("First name cannot be empty.")
        return value

    def validate_last_name(self, value):
        """
        Validate the last name.

        Args:
            value (str): The last name to validate.

        Returns:
            str: The validated last name.

        Raises:
            serializers.ValidationError: If the last name is invalid.
        """
        if value and not value.strip():
            raise serializers.ValidationError("Last name cannot be empty.")
        return value



class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user information.

    This serializer is used to provide user information including
    username, first_name, last_name, email, and phone.
    """

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
        ]
        ordering = ["id"]