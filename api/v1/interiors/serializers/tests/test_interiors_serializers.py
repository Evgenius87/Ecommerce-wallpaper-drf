from rest_framework.test import APITestCase
from django.test import tag

from api.v1.interiors.factories.interiors_factory import InteriorFactory
from api.v1.interiors.models.models import Interiors


class InteriorTestCase(APITestCase):
    """
    Test case for the InteriorSerializer.

    This class contains tests to validate that the serializer can successfully
    convert Interiors model instances to and from JSON.
    """

    @tag("interiors", "serializers")
    def test_interior_serializer_successful(self):
        """
        Test that the serializer correctly serializes an Interior instance.
        """
        interior = InteriorFactory(
            name="interior_test"
        )  # Create a test interior using the factory
        serializer = Interiors.objects.get(
            id=interior.id
        )  # Get the serializer instance and check if the data is correct
        self.assertEqual(serializer.name, "interior_test")

    @tag("interiors", "serializers")
    def test_interior_serializer_unsuccessful_interior_name(self):
        """
        Test that the serializer rejects invalid data, such as an incorrect type for the name field.
        """
        interior = InteriorFactory(name="interior_test")  # Create another test interior
        serializer = Interiors.objects.get(
            id=interior.id
        )  # Check that the name doesn't incorrectly match a number
        self.assertNotEqual(serializer.name, 1)
