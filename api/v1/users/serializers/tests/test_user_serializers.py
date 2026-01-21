from django.test import TestCase
from rest_framework.exceptions import ValidationError

from api.v1.users.serializers.user_serializers import UserUpdateSerializer, UserSerializer
from api.v1.users.factories.users_factory import UserFactory


class UserSerializerTest(TestCase):
    """Test cases for the UserSerializer."""

    def setUp(self):
        """Set up test data."""
        self.user = UserFactory(
            username="testuser",
            first_name="Test",
            last_name="User",
            email="test@example.com",
            phone="1234567890"
        )
        self.serializer = UserSerializer(instance=self.user)

    def test_user_serializer_contains_expected_fields(self):
        """Test that UserSerializer contains the expected fields."""
        data = self.serializer.data
        expected_fields = ["username", "first_name", "last_name", "email", "phone"]
        self.assertEqual(set(data.keys()), set(expected_fields))

    def test_user_serializer_field_content(self):
        """Test that UserSerializer data matches the user instance data."""
        data = self.serializer.data
        self.assertEqual(data["username"], self.user.username)
        self.assertEqual(data["first_name"], self.user.first_name)
        self.assertEqual(data["last_name"], self.user.last_name)
        self.assertEqual(data["email"], self.user.email)
        self.assertEqual(data["phone"], self.user.phone)

    def test_user_serializer_with_null_values(self):
        """Test UserSerializer with null values for optional fields."""
        user = UserFactory(
            username="nulluser",
            first_name="",
            last_name="",
            email=None,
            phone=None
        )
        serializer = UserSerializer(instance=user)
        data = serializer.data

        self.assertEqual(data["username"], "nulluser")
        self.assertEqual(data["first_name"], "")
        self.assertEqual(data["last_name"], "")
        self.assertEqual(data["email"], None)
        self.assertEqual(data["phone"], None)

    def test_serialization_of_multiple_users(self):
        """Test serialization of multiple users."""
        users = [
            self.user,
            UserFactory(username="user2", email="user2@example.com"),
            UserFactory(username="user3", email="user3@example.com")
        ]

        serializer = UserSerializer(users, many=True)
        data = serializer.data

        self.assertEqual(len(data), 3)
        self.assertEqual(data[0]["username"], self.user.username)
        self.assertEqual(data[1]["username"], "user2")
        self.assertEqual(data[2]["username"], "user3")



class AdditionalUserSerializerTest(TestCase):
    """Additional test cases for the UserSerializer to improve coverage."""

    def setUp(self):
        """Set up test data."""
        self.user = UserFactory(
            username="testuser",
            first_name="Test",
            last_name="User",
            email="test@example.com",
            phone="1234567890"
        )

    def test_user_ordering(self):
        """Test the ordering specified in the Meta class."""

        user2 = UserFactory(username="auser")
        user3 = UserFactory(username="zuser")

        self.assertEqual(UserSerializer.Meta.ordering, ["id"])


from django.test import TestCase
from rest_framework.exceptions import ValidationError

from api.v1.users.serializers.user_serializers import UserUpdateSerializer
from api.v1.users.factories.users_factory import UserFactory


class UserUpdateSerializerTest(TestCase):
    """Test cases for the UserUpdateSerializer."""

    def setUp(self):
        """Set up test data."""
        self.user = UserFactory(
            username="testuser",
            first_name="Test",
            last_name="User",
            email="test@example.com",
            phone="1234567890"
        )

    def test_user_update_serializer_contains_expected_fields(self):
        """Test that UserUpdateSerializer contains the expected fields."""
        serializer = UserUpdateSerializer()
        expected_fields = ["phone", "first_name", "last_name"]
        self.assertEqual(set(serializer.fields.keys()), set(expected_fields))

    def test_valid_phone_number_update(self):
        """Test updating with a valid phone number."""
        data = {"phone": "+380991234567"}
        serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)

        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()
        self.assertEqual(updated_user.phone, "+380991234567")

    def test_valid_first_name_update(self):
        """Test updating with a valid first name."""
        data = {"first_name": "UpdatedTest"}
        serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)

        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()
        self.assertEqual(updated_user.first_name, "UpdatedTest")

    def test_valid_last_name_update(self):
        """Test updating with a valid last name."""
        data = {"last_name": "UpdatedUser"}
        serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)

        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()
        self.assertEqual(updated_user.last_name, "UpdatedUser")

    def test_update_all_fields_at_once(self):
        """Test updating all fields simultaneously."""
        data = {
            "phone": "+380991234567",
            "first_name": "NewFirst",
            "last_name": "NewLast"
        }
        serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)

        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()
        self.assertEqual(updated_user.phone, "+380991234567")
        self.assertEqual(updated_user.first_name, "NewFirst")
        self.assertEqual(updated_user.last_name, "NewLast")


    def test_empty_string_values_are_allowed(self):
        """Test that empty string values are allowed (they bypass validation)."""
        data = {
            "phone": "",
            "first_name": "",
            "last_name": ""
        }
        serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)

        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()
        self.assertEqual(updated_user.phone, "")
        self.assertEqual(updated_user.first_name, "")
        self.assertEqual(updated_user.last_name, "")

    def test_partial_update_phone_only(self):
        """Test partial update with only phone field."""
        original_first_name = self.user.first_name
        original_last_name = self.user.last_name

        data = {"phone": "+380501234567"}
        serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)

        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()

        # Updated field
        self.assertEqual(updated_user.phone, "+380501234567")
        # Unchanged fields
        self.assertEqual(updated_user.first_name, original_first_name)
        self.assertEqual(updated_user.last_name, original_last_name)

    def test_partial_update_first_name_only(self):
        """Test partial update with only first_name field."""
        original_phone = self.user.phone
        original_last_name = self.user.last_name

        data = {"first_name": "PartialUpdate"}
        serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)

        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()

        # Updated field
        self.assertEqual(updated_user.first_name, "PartialUpdate")
        # Unchanged fields
        self.assertEqual(updated_user.phone, original_phone)
        self.assertEqual(updated_user.last_name, original_last_name)

    def test_empty_data_update(self):
        """Test update with empty data dictionary."""
        original_phone = self.user.phone
        original_first_name = self.user.first_name
        original_last_name = self.user.last_name

        data = {}
        serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)

        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()

        # All fields should remain unchanged
        self.assertEqual(updated_user.phone, original_phone)
        self.assertEqual(updated_user.first_name, original_first_name)
        self.assertEqual(updated_user.last_name, original_last_name)

    def test_serializer_without_instance(self):
        """Test serializer validation without instance (for create operations)."""
        data = {
            "phone": "+380991234567",
            "first_name": "New",
            "last_name": "User"
        }
        serializer = UserUpdateSerializer(data=data)

        # Should be valid for data validation
        self.assertTrue(serializer.is_valid())


    def test_valid_non_empty_strings(self):
        """Test validation with valid non-empty strings."""
        test_cases = [
            {"phone": "123"},
            {"phone": " 123 "},  # Should be valid as it contains non-space characters
            {"first_name": "A"},
            {"first_name": " John "},
            {"last_name": "B"},
            {"last_name": " Doe "},
        ]

        for data in test_cases:
            with self.subTest(data=data):
                serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)
                self.assertTrue(serializer.is_valid(), f"Failed for data: {data}, errors: {serializer.errors}")

    def test_empty_strings_bypass_validation(self):
        """Test that empty strings bypass custom validation methods."""
        test_cases = [
            {"phone": ""},
            {"first_name": ""},
            {"last_name": ""},
        ]

        for data in test_cases:
            with self.subTest(data=data):
                serializer = UserUpdateSerializer(instance=self.user, data=data, partial=True)
                self.assertTrue(serializer.is_valid(),
                                f"Empty string should be valid: {data}, errors: {serializer.errors}")

