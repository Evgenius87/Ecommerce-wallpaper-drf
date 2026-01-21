import factory

from api.v1.interiors.models.models import Interiors
from api.v1.images.factories.image_factories import ImageFactory


class InteriorFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating test instances of the Interiors model.

    This factory uses Django's ORM to create objects for testing.
    - 'name': Generates a fake name for the interior using Faker.
    - 'image': Uses an ImageField to simulate an image file upload, providing a test image.

    Attributes:
        model (DjangoModel): References the Interiors model.
    """

    class Meta:
        model = Interiors

    name = factory.Faker("name")  # Faker generates random data for the name field
    image = factory.SubFactory(ImageFactory) # Generates a subfactory
