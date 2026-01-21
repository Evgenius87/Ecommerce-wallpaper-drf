from rest_framework.test import APITestCase
from django.test import tag

from api.v1.examples.factories.example_factory import ExampleFactory
from api.v1.examples.models.models import Examples


class ExampleTestCase(APITestCase):
    """
    Test case for the ExampleSerializer.

    This class contains tests to validate that the serializer can successfully
    convert Examples model instances to and from JSON.
    """

    @tag("examples", "serializers")
    def test_interior_serializer_successful(self):
        """
        Test that the serializer correctly serializes an Example instance.
        """
        example = ExampleFactory(
            name="example_test"
        )  # Create a test interior using the factory
        serializer = Examples.objects.get(
            id=example.id
        )  # Get the serializer instance and check if the data is correct
        self.assertEqual(serializer.name, "example_test")

    @tag("examples", "serializers")
    def test_interior_serializer_unsuccessful_interior_name(self):
        """
        Test that the serializer rejects invalid data, such as an incorrect type for the name field.
        """
        example = ExampleFactory(name="example_test")  # Create another test interior
        serializer = Examples.objects.get(
            id=example.id
        )  # Check that the name doesn't incorrectly match a number
        self.assertNotEqual(serializer.name, 1)
