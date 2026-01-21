from rest_framework.test import APITestCase
from django.test import tag

from api.v1.images.models.models import Images
from api.v1.images.serializers.images_serializer import ImagesSerializer


class ImagesSerializerTestCase(APITestCase):

    def setUp(self):
        """
        Set up the test data for an image instance. This data will be used
        to create an image instance for the test methods.
        """
        self.image_data = {
            "name": "test_image",
            "type": "jpeg",
            "url": "http://example.com/test_image.jpg",
            "size": 2048,
            "uploaded_at": "2024-01-01T12:00:00Z",
            "updated_at": "2024-01-01T12:00:00Z",
        }
        self.image = Images.objects.create(**self.image_data)

    @tag("images", "serializers")
    def test_image_serializer_valid(self):
        """
        Test that the serializer correctly serializes valid image data.
        This ensures that the serialized data matches the original input data.
        """
        serializer = ImagesSerializer(data=self.image_data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.data["name"], "test_image")
        self.assertEqual(serializer.data["type"], "jpeg")
        self.assertEqual(serializer.data["url"], "http://example.com/test_image.jpg")
        self.assertEqual(serializer.data["size"], 2048)

    @tag("images", "serializers", "create")
    def test_image_serializer_create(self):
        """
        Test that the serializer correctly creates an image instance
        from valid data, and that the saved image matches the input data.
        """
        data = {
            "name": "new_image",
            "type": "png",
            "url": "http://example.com/new_image.png",
            "size": 1024,
            "uploaded_at": "2024-02-01T12:00:00Z",
            "updated_at": "2024-02-01T12:00:00Z",
        }
        serializer = ImagesSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        image = serializer.save()

        self.assertEqual(image.name, "new_image")
        self.assertEqual(image.type, "png")
        self.assertEqual(image.url, "http://example.com/new_image.png")
        self.assertEqual(image.size, 1024)

    @tag("images", "serializers", "invalid")
    def test_image_serializer_invalid_data(self):
        """
        Test that the serializer raises validation errors when invalid data
        is provided, such as empty name or negative size.
        """
        invalid_data = {
            "name": "",
            "type": "jpeg",
            "url": "http://example.com/test_image.jpg",
            "size": -1,
            "uploaded_at": "2024-01-01T12:00:00Z",
            "updated_at": "2024-01-01T12:00:00Z",
        }
        serializer = ImagesSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)
        self.assertIn("size", serializer.errors)

    @tag("images", "serializers", "required-fields")
    def test_image_serializer_missing_required_fields(self):
        """
        Test that the serializer raises validation errors when required fields
        such as 'name' are missing from the data.
        """
        missing_fields_data = {
            "type": "jpeg",
            "url": "http://example.com/test_image.jpg",
            "size": 2048,
            "uploaded_at": "2024-01-01T12:00:00Z",
            "updated_at": "2024-01-01T12:00:00Z",
        }
        serializer = ImagesSerializer(data=missing_fields_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    @tag("images", "serializers", "update")
    def test_image_serializer_update(self):
        """
        Test that the serializer correctly updates an existing image instance
        with new data, and that the updated image matches the new data.
        """
        updated_data = {
            "name": "updated_image",
            "type": "png",
            "url": "http://example.com/updated_image.png",
            "size": 2048,
            "uploaded_at": "2024-03-01T12:00:00Z",
            "updated_at": "2024-03-01T12:00:00Z",
        }
        serializer = ImagesSerializer(instance=self.image, data=updated_data)
        self.assertTrue(serializer.is_valid())
        updated_image = serializer.save()

        self.assertEqual(updated_image.name, "updated_image")
        self.assertEqual(updated_image.type, "png")
        self.assertEqual(updated_image.url, "http://example.com/updated_image.png")
        self.assertEqual(updated_image.size, 2048)
