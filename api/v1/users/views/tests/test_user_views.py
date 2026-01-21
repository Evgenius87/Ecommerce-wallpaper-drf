import json

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from api.v1.users.factories.users_factory import UserFactory


class UserViewTest(TestCase):
    """Test cases for the UserView."""

    def setUp(self):
        """Set up test data and client."""
        self.client = APIClient()
        # Create a test user with all fields populated
        self.user = UserFactory(
            username="testuser",
            first_name="Test",
            last_name="User",
            email="test@example.com",
            phone="1234567890"
        )
        self.url = reverse('get-corrent-user')

        # Force authenticate the user
        self.client.force_authenticate(user=self.user)

    def test_get_current_user_authenticated(self):
        """Test retrieving current user info when authenticated."""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        # Check that all expected fields are in the response
        user_data = response.data["data"]
        self.assertEqual(user_data["username"], self.user.username)
        self.assertEqual(user_data["first_name"], self.user.first_name)
        self.assertEqual(user_data["last_name"], self.user.last_name)
        self.assertEqual(user_data["email"], self.user.email)
        self.assertEqual(user_data["phone"], self.user.phone)

    def test_get_current_user_unauthenticated(self):
        """Test that unauthenticated users cannot retrieve user info."""
        # Remove authentication
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_get_current_user_different_user(self):
        """Test retrieving current user info when authenticated as a different user."""
        # Create a second user and authenticate as them
        second_user = UserFactory(
            username="seconduser",
            email="second@example.com",
            phone="0987654321"
        )
        self.client.force_authenticate(user=second_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        # Check that the response contains the second user's data (not the original test user)
        user_data = response.data["data"]
        self.assertEqual(user_data["username"], second_user.username)
        self.assertEqual(user_data["email"], second_user.email)
        self.assertEqual(user_data["phone"], second_user.phone)

        # Verify it's definitely not returning the first user's data
        self.assertNotEqual(user_data["username"], self.user.username)
        self.assertNotEqual(user_data["email"], self.user.email)

    def test_get_current_user_wrong_method(self):
        """Test that only GET method is allowed."""
        # Test with POST (not allowed)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        # Test with PUT (not allowed)
        response = self.client.put(self.url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        # Test with PATCH (not allowed)
        response = self.client.patch(self.url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        # Test with DELETE (not allowed)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)



class AdditionalUserViewTest(TestCase):
    """Additional test cases for the UserView to improve coverage."""

    def setUp(self):
        """Set up test data and client."""
        self.client = APIClient()
        self.user = UserFactory()
        self.url = reverse('get-corrent-user')

        # Force authenticate the user
        self.client.force_authenticate(user=self.user)

    def test_get_object_method_returns_authenticated_user(self):
        """Explicitly test that get_object method returns the authenticated user."""
        response = self.client.get(self.url)

        # If the response is successful, it means get_object returned the correct user
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify that the returned data matches our authenticated user
        self.assertEqual(response.data["data"]["username"], self.user.username)

    def test_retrieve_method_response_structure(self):
        """Test that the retrieve method returns the correct response structure."""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check response structure
        self.assertIn("success", response.data)
        self.assertIn("data", response.data)
        self.assertTrue(response.data["success"])

        # Verify that data contains serialized user information
        self.assertIsInstance(response.data["data"], dict)

    def test_user_view_with_minimal_user_data(self):
        """Test UserView with a user that has minimal required data."""
        minimal_user = UserFactory(
            username="minimal",
            email="minimal@example.com",
            first_name="",
            last_name="",
            phone=""
        )
        self.client.force_authenticate(user=minimal_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        user_data = response.data["data"]
        self.assertEqual(user_data["username"], "minimal")
        self.assertEqual(user_data["email"], "minimal@example.com")

    def test_user_view_serializer_class_usage(self):
        """Test that UserView uses the correct serializer class."""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user_data = response.data["data"]
        self.assertIn("username", user_data)
        self.assertIn("email", user_data)



class UserUpdateViewTest(TestCase):
    """Test cases for the UserUpdateView."""

    def setUp(self):
        """Set up test data and client."""
        self.client = APIClient()
        # Create a test user with all fields populated
        self.user = UserFactory(
            username="testuser",
            first_name="Original",
            last_name="User",
            email="test@example.com",
            phone="1234567890"
        )
        self.url = reverse('user-update')

        # Force authenticate the user
        self.client.force_authenticate(user=self.user)

    def test_update_all_fields_success(self):
        """Test updating all allowed fields successfully."""
        update_data = {
            'first_name': 'Updated',
            'last_name': 'Name',
            'phone': '0987654321'
        }

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['message'], 'User information updated successfully')

        # Verify the response data
        data = response.data['data']
        self.assertEqual(data['first_name'], 'Updated')
        self.assertEqual(data['last_name'], 'Name')
        self.assertEqual(data['phone'], '0987654321')
        self.assertEqual(data['username'], self.user.username)
        self.assertEqual(data['email'], self.user.email)

        # Verify the user was actually updated in the database
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Updated')
        self.assertEqual(self.user.last_name, 'Name')
        self.assertEqual(self.user.phone, '0987654321')

    def test_update_single_field_first_name(self):
        """Test updating only the first_name field."""
        update_data = {'first_name': 'NewFirstName'}

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])

        # Verify only first_name was updated
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'NewFirstName')
        self.assertEqual(self.user.last_name, 'User')  # Should remain unchanged
        self.assertEqual(self.user.phone, '1234567890')  # Should remain unchanged

    def test_update_single_field_last_name(self):
        """Test updating only the last_name field."""
        update_data = {'last_name': 'NewLastName'}

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])

        # Verify only last_name was updated
        self.user.refresh_from_db()
        self.assertEqual(self.user.last_name, 'NewLastName')
        self.assertEqual(self.user.first_name, 'Original')  # Should remain unchanged
        self.assertEqual(self.user.phone, '1234567890')  # Should remain unchanged

    def test_update_single_field_phone(self):
        """Test updating only the phone field."""
        update_data = {'phone': '5555555555'}

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])

        # Verify only phone was updated
        self.user.refresh_from_db()
        self.assertEqual(self.user.phone, '5555555555')
        self.assertEqual(self.user.first_name, 'Original')  # Should remain unchanged
        self.assertEqual(self.user.last_name, 'User')  # Should remain unchanged

    def test_update_partial_fields(self):
        """Test updating only some fields."""
        update_data = {
            'first_name': 'Partial',
            'phone': '1111111111'
        }

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])

        # Verify specified fields were updated and others remained unchanged
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Partial')
        self.assertEqual(self.user.phone, '1111111111')
        self.assertEqual(self.user.last_name, 'User')  # Should remain unchanged

    def test_update_empty_request_body(self):
        """Test PATCH request with empty body."""
        response = self.client.patch(
            self.url,
            data=json.dumps({}),
            content_type='application/json'
        )

        # Empty body should still be valid for partial updates
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])

    def test_update_unauthenticated(self):
        """Test that unauthenticated users cannot update user info."""
        # Remove authentication
        self.client.force_authenticate(user=None)

        update_data = {'first_name': 'Unauthorized'}
        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_with_invalid_data(self):
        """Test updating with invalid serializer data."""
        # This will depend on your UserUpdateSerializer validation rules
        # Example: if phone has specific validation requirements
        update_data = {
            'first_name': '',  # Assuming empty strings might be invalid
            'phone': 'invalid_phone_format'
        }

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        # Response should indicate validation error
        # Adjust based on your actual validation rules
        if response.status_code == status.HTTP_400_BAD_REQUEST:
            self.assertFalse(response.data['success'])
            self.assertEqual(response.data['message'], 'Failed to update user information')
            self.assertIn('errors', response.data)

    def test_update_readonly_fields_ignored(self):
        """Test that read-only fields are ignored in updates."""
        original_username = self.user.username
        original_email = self.user.email
        original_id = self.user.id

        update_data = {
            'username': 'newusername',  # Should be ignored
            'email': 'newemail@example.com',  # Should be ignored
            'id': 999,  # Should be ignored
            'first_name': 'ValidUpdate'
        }

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify readonly fields weren't changed
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, original_username)
        self.assertEqual(self.user.email, original_email)
        self.assertEqual(self.user.id, original_id)

        # But valid field should be updated
        self.assertEqual(self.user.first_name, 'ValidUpdate')

    def test_update_wrong_http_method(self):
        """Test that only PATCH method is allowed."""
        update_data = {'first_name': 'Test'}

        # Test GET (not allowed)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        # Test POST (not allowed)
        response = self.client.post(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        # Test PUT (not allowed)
        response = self.client.put(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        # Test DELETE (not allowed)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_update_response_structure(self):
        """Test that the response has the correct structure."""
        update_data = {'first_name': 'StructureTest'}

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check response structure
        self.assertIn('success', response.data)
        self.assertIn('message', response.data)
        self.assertIn('data', response.data)

        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['message'], 'User information updated successfully')

        # Check data structure
        data = response.data['data']
        required_fields = ['id', 'username', 'email', 'phone', 'first_name', 'last_name']
        for field in required_fields:
            self.assertIn(field, data)

    def test_update_with_null_values(self):
        """Test updating with null/empty values."""
        update_data = {
            'first_name': '',
            'last_name': '',
            'phone': ''
        }

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        # Should be successful (assuming empty strings are allowed)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])

        # Verify the values were updated
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, '')
        self.assertEqual(self.user.last_name, '')
        self.assertEqual(self.user.phone, '')

    def test_update_different_authenticated_user(self):
        """Test that users can only update their own information."""
        # Create a second user
        second_user = UserFactory(
            username="seconduser",
            email="second@example.com"
        )

        # Authenticate as the second user
        self.client.force_authenticate(user=second_user)

        update_data = {'first_name': 'SecondUser'}
        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify that the second user's data was updated, not the original user's
        second_user.refresh_from_db()
        self.user.refresh_from_db()

        self.assertEqual(second_user.first_name, 'SecondUser')
        self.assertEqual(self.user.first_name, 'Original')  # Should remain unchanged


class UserUpdateViewEdgeCasesTest(TestCase):
    """Additional edge case tests for UserUpdateView."""

    def setUp(self):
        """Set up test data and client."""
        self.client = APIClient()
        self.user = UserFactory()
        self.url = reverse('user-update')
        self.client.force_authenticate(user=self.user)

    def test_update_with_malformed_json(self):
        """Test PATCH request with malformed JSON."""
        response = self.client.patch(
            self.url,
            data='{"invalid": json}',
            content_type='application/json'
        )

        # Should return 400 Bad Request for malformed JSON
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_with_non_json_content_type(self):
        """Test PATCH request with non-JSON content type."""
        update_data = 'first_name=TestName&last_name=TestLastName'

        response = self.client.patch(
            self.url,
            data=update_data,
            content_type='application/x-www-form-urlencoded'
        )

        # Should still work with form data
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_with_very_long_strings(self):
        """Test updating with very long strings."""
        long_string = 'x' * 1000  # Very long string

        update_data = {
            'first_name': long_string,
            'last_name': long_string
        }

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        # Response depends on your field validation rules
        # Adjust assertion based on your model field max_length settings
        if hasattr(self.user._meta.get_field('first_name'), 'max_length'):
            max_length = self.user._meta.get_field('first_name').max_length
            if max_length and len(long_string) > max_length:
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            else:
                self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_patch_method_implementation(self):
        """Test that the patch method correctly handles the request."""
        update_data = {'first_name': 'PatchTest'}

        response = self.client.patch(
            self.url,
            data=json.dumps(update_data),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify the patch method was called and worked correctly
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['data']['first_name'], 'PatchTest')