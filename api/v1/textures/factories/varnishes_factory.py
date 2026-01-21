import factory

from api.v1.textures.models.models import Varnish


class VarnishFactory(factory.django.DjangoModelFactory):
    """
        Factory for creating instances of the Varnish model for testing.

        This factory is used to generate test data for the Varnish model in Django.
        It provides default values for `retail_price` and `discount_price`, which
        can be overridden when creating instances.

        Attributes:
            retail_price (Decimal): Default retail price for varnish.
            discount_price (Decimal): Default discount price for varnish.

        Usage example:
            varnish = VarnishFactory(retail_price=250, discount_price=150)
        """
    class Meta:
        model = Varnish

    retail_price = 200
    discount_price = 100

