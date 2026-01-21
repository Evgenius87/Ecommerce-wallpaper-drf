from django.test import tag
from rest_framework.test import APITestCase

from api.v1.examples.factories.example_factory import ExampleFactory


# class InteriorTestCase(APITestCase):
#     """
#     Test case for the Examples model.

#     This class contains tests for the basic functionality of the Examples model,
#     including:
#     - Creation of an Examples instance.
#     - Correct storage of the name and image fields.
#     - String representation of the model.
#     """

#     @tag("examples", "models")
#     def test_interior_model(self):
#         """
#         Test that the Interior model is correctly created and its fields are properly set.

#         """
#         example = ExampleFactory(
#             name="example_test"
#         )  # Create a test interior using the factory
#         self.assertEqual(
#             example.name, "example_test"
#         )  # Check if the created interior's name matches the provided name
#         image_name = example.image.name.split("/")[
#             -1
#         ]  # Ensure the image name is correctly generated and formatted
#         # self.assertTrue(image_name.startswith("test_image"))
#         self.assertEqual(
#             example.__str__(), "1 - example_test"
#         )  # Test the __str__ method output
