import factory

from api.v1.textures.models.models import GluePrice


class GluePriceFactory(factory.django.DjangoModelFactory):
    """
    Factory class for generating test instances of the 'GluePrice' model.

    This class generates fake data for the 'GluePrice' model, which represents
    the pricing for glue based on the area range. It is primarily used for testing purposes.

    The factory uses default values for the 'area_from', 'area_to', and 'price' fields, but these can be customized when creating instances.

    Example Usage:
        glue_price = GluePriceFactory()
        # This will create a new instance of the GluePrice model with default values.

    Default values:
        - area_from: 0 (The starting area in square meters)
        - area_to: 10 (The ending area in square meters)
        - price: 10.00 (The price for the given area range)
    """
    
    class Meta:
        model = GluePrice

    area_from = 0
    area_to = 10
    price = 10.00
