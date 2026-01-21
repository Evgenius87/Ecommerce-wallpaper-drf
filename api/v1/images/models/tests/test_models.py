from django.test import TestCase
from django.test import tag

from api.v1.images.models import Images


class ImagesModelTestCase(TestCase):

    def setUp(self):
        """
        Set up the test data for an image instance. This data will be used
        to test the model functionality, including validations, field values, 
        and timestamps.
        """
        self.image_data = {
            "name": "test_image",
            "type": "jpeg",
            "url": "http://example.com/test_image.jpg",
            "size": 2048,
        }
        self.image = Images.objects.create(**self.image_data)

    @tag("images", "models")
    def test_image_model_fields(self):
        """
        Test that the fields of the model are correctly populated and stored.
        This checks that the data stored in the database matches the input.
        """
        self.assertEqual(self.image.name, "test_image")
        self.assertEqual(self.image.type, "jpeg")
        self.assertEqual(self.image.url, "http://example.com/test_image.jpg")
        self.assertEqual(self.image.size, 2048)

    @tag("images", "models")
    def test_image_name_unique_constraint(self):
        """
        Test that the 'name' field enforces uniqueness. The model should raise
        an IntegrityError if attempting to create an image with a duplicate name.
        """
        duplicate_image_data = {
            "name": "test_image",
            "type": "png",
            "url": "http://example.com/duplicate_image.png",
            "size": 1024,
        }
        with self.assertRaises(Exception):
            Images.objects.create(**duplicate_image_data)

    @tag("images", "models")
    def test_image_size_optional(self):
        """
        Test that the 'size' field is optional, and an image can be created
        without providing a value for it.
        """
        image_without_size = Images.objects.create(
            name="image_without_size",
            type="bmp",
            url="http://example.com/image_without_size.bmp"
        )
        self.assertIsNone(image_without_size.size)

