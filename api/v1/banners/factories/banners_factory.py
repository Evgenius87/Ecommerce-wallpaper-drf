import factory

from api.v1.banners.models.models import Banners
from api.v1.images.factories.image_factories import ImageFactory


class BannerFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating test instances of the Banner model.
    """

    class Meta:
        model = Banners

    title = factory.Faker("sentence", nb_words=3)  
    subtitle = factory.Faker("sentence", nb_words=6) 
    image = factory.SubFactory(ImageFactory)  
    link = factory.Faker("url") 
    is_active = True  
