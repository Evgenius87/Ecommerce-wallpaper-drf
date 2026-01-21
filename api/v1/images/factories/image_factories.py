import factory
from django.utils.timezone import now

from api.v1.images.models.models import Images


class ImageFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating instances of the 'Images' model for testing purposes.

    This factory uses the `factory_boy` library to generate mock data for the 'Images' model, which is useful for 
    generating test data in unit tests or integration tests.

    Model Fields:
        - name (str): The name of the image, set to a static value 'test_image' for this factory.
        - type (str): A random word to represent the type of the image, generated using Faker.
        - url (str): A fake image URL, generated using Faker.
        - size (int): The size of the image in bytes, randomly generated between 1KB and 10MB.
        - uploaded_at (datetime): The timestamp when the image was uploaded, set to the current time.
        - updated_at (datetime): The timestamp when the image was last updated, set to the current time.

    Example:
        image = ImageFactory()
        - This creates a new `Images` instance with random fake data for its fields.
    """
    
    class Meta:
        model = Images

    name = factory.Faker("name")
    type = factory.Faker("word")
    url = factory.Faker("image_url")
    size = factory.Faker("random_int", min=1024, max=10485760)
    uploaded_at = factory.LazyFunction(now)
    updated_at = factory.LazyFunction(now)
