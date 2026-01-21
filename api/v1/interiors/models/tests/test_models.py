from django.test import tag
from rest_framework.test import APITestCase

from api.v1.interiors.factories.interiors_factory import InteriorFactory


# class InteriorTestCase(APITestCase):
#     """
#     Test case for the Interiors model.

#     This class contains tests for the basic functionality of the Interiors model,
#     including:
#     - Creation of an Interior instance.
#     - Correct storage of the name and image fields.
#     - String representation of the model.
#     """

#     @tag("interiors", "models")
#     def test_interior_model(self):
#         """
#         Test that the Interior model is correctly created and its fields are properly set.

#         """
#         interior = InteriorFactory(
#             name="interior_test"
#         )  # Create a test interior using the factory
#         self.assertEqual(
#             interior.name, "interior_test"
#         )  # Check if the created interior's name matches the provided name
#         image_name = interior.image.name.split("/")[
#             -1
#         ]  # Ensure the image name is correctly generated and formatted
#         # self.assertTrue(image_name.startswith("test_image"))
#         self.assertEqual(
#             interior.__str__(), "1 - interior_test"
#         )  # Test the __str__ method output
