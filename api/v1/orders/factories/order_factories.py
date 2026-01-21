import factory

from datetime import datetime
from factory.django import DjangoModelFactory

from api.v1.orders.models.models import Delivery, Order, OrderItem, Additional
from api.v1.textures.factories.textures_factory import TextureFactory
from api.v1.users.models.models import User
from api.v1.products.factories.product_factories import  ProductFactory
from api.v1.promocodes.factories.promocodes_factory import PromoCodeFactory


class DeliveryFactory(DjangoModelFactory):
    class Meta:
        model = Delivery

    delivery_city_np = factory.Faker("city")
    delivery_department_np = factory.Faker("street_name")


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Faker("user_name")
    email = factory.Faker("email")
    password = factory.Faker("password")


#
class OrderFactory(DjangoModelFactory):
    class Meta:
        model = Order

    user_fk = factory.SubFactory(UserFactory)
    metadata = factory.LazyFunction(lambda: {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "phone": "+380123456789",
    })
    comment = factory.Faker("text", max_nb_chars=200)
    delivery_fk = factory.SubFactory(DeliveryFactory)
    payment_type = factory.Iterator(Order.PaymentType.values)
    is_quick_order = factory.Faker("boolean")
    created_at = factory.LazyFunction(lambda: datetime.now().isoformat())
    # promo_code = factory.SubFactory(PromoCodeFactory)



class OrderItemFactory(DjangoModelFactory):
    class Meta:
        model = OrderItem

    width = factory.Faker("pydecimal", left_digits=2, right_digits=0, positive=True)
    height = factory.Faker("pydecimal", left_digits=2, right_digits=0, positive=True)
    is_size_with_margin = factory.Faker("boolean")
    is_divided_into_rolls = factory.Faker("boolean")
    texture_fk = factory.SubFactory(TextureFactory)
    service_city = factory.Faker("city")
    price = factory.Faker("pydecimal", left_digits=5, right_digits=2, positive=False)
    quantity = factory.Faker("random_int", min=1, max=100)
    order_fk = factory.SubFactory(OrderFactory)
    product_fk = factory.SubFactory(ProductFactory)
    crop_image = None
    custom_image = None
    custom_color = factory.Faker("color_name")


class AdditionalFactory(DjangoModelFactory):
    class Meta:
        model = Additional

    is_premium = factory.Faker("boolean")
    is_with_glue = factory.Faker("boolean")
    is_covering_varnish = factory.Faker("boolean")
    order_item_fk = factory.SubFactory(OrderItemFactory)
