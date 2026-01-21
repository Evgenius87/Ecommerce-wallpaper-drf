import factory
import uuid

from api.v1.textures.models.models import Textures
from api.v1.images.factories.image_factories import ImageFactory


class TextureFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating instances of the 'Textures' model for testing purposes.

    This factory uses the `factory_boy` library to generate mock data for the 'Textures' model, which is useful for 
    creating test data in unit tests or integration tests.

    Model Fields:
        - name (str): The name of the texture, generated using Faker.
        - slug (str): A URL-friendly version of the texture name, generated using Faker.
        - image (str): A fake URL for the texture image, generated using Faker.
        - description (str): A description of the texture, generated using Faker.
        - is_varnish_coating (bool): Whether the texture has varnish coating, set to `False` by default.
        - standard_price (decimal): The standard price of the texture, generated using Faker.
        - premium_price (decimal): The premium price of the texture, generated using Faker.
        - standard_price_with_discount (decimal): The standard price with discount, generated using Faker.
        - premium_price_with_discount (decimal): The premium price with discount, generated using Faker.
        - varnish_price (decimal): The price for varnish coating, generated using Faker.
        - varnish_price_with_discount (decimal): The varnish price with discount, generated using Faker.

    Example:
        texture = TextureFactory()
        - This creates a new `Textures` instance with random fake data.
    """
    
    class Meta:
        model = Textures

    name = factory.Faker("name")
    slug = factory.Faker("slug")
    image = factory.SubFactory(ImageFactory, name=factory.LazyAttribute(lambda o: f"test_image_{uuid.uuid4()}"))
    description = factory.Faker("text")
    is_varnish_coating = False
    standard_price = factory.Faker(
        "pydecimal", left_digits=5, right_digits=2, positive=True
    )
    premium_price = factory.Faker(
        "pydecimal", left_digits=5, right_digits=2, positive=True
    )
    standard_price_with_discount = factory.Faker(
        "pydecimal", left_digits=5, right_digits=2, positive=True
    )
    premium_price_with_discount = factory.Faker(
        "pydecimal", left_digits=5, right_digits=2, positive=True
    )

