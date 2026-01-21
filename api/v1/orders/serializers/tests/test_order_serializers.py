import io
from PIL import Image

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import tag
from rest_framework.test import APITestCase

from api.v1.orders.serializers import (
    AdditionalSerializer,
    OrderItemSerializer,
    OrderQuickSerializer,
    DeliverySerializer,
    MetadataSerializer,
    OrderSerializer,
    OrderOneItemSerializer
)
from api.v1.products.factories.product_factories import ProductFactory
from api.v1.orders.factories import (
    DeliveryFactory,
    OrderFactory,
    OrderItemFactory,
    AdditionalFactory,
)
from api.v1.textures.factories.textures_factory import TextureFactory


class TestAdditionalSerializer(APITestCase):

    def setUp(self):
        self.additional_data = {
            "is_premium": True,
            "is_with_glue": False,
            "is_covering_varnish": True,
        }

    @tag("orders", "serializers")
    def test_additional_serializer_valid_data(self):
        """
        Test that the serializer validates correct data successfully.
        """
        serializer = AdditionalSerializer(data=self.additional_data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data, self.additional_data)

    @tag("orders", "serializers")
    def test_additional_serializer_invalid_data(self):
        """
        Test that the serializer catches invalid data (e.g., non-boolean values).
        """
        invalid_data = {
            "is_premium": "Invalid value",
            "is_with_glue": False,
            "is_covering_varnish": True,
        }
        serializer = AdditionalSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("is_premium", serializer.errors)


class OrderItemSerializerTestCase(APITestCase):
    def setUp(self):
        self.order = OrderFactory()
        self.product = ProductFactory()
        self.texture = TextureFactory()

    @tag("orders", "serializers")
    def generate_test_image(self, name="test_crop.jpg"):
        image = Image.new("RGB", (10, 10), color="red")
        image_bytes = io.BytesIO()
        image.save(image_bytes, format="JPEG")
        image_bytes.seek(0)
        return SimpleUploadedFile(name=name, content=image_bytes.read(), content_type="image/jpeg")

    @tag("orders", "serializers")
    def test_valid_data(self):
        crop_image = self.generate_test_image()
        custom_image = self.generate_test_image()
        data = {
            "width": "50",
            "height": "30",
            "is_size_with_margin": True,
            "is_divided_into_rolls": False,
            "texture_fk": self.texture.id,
            "service_city": "Kyiv",
            "price": "1000.00",
            "product_fk": self.product.id,
            "crop_image": crop_image,
            "custom_image": custom_image,
            "custom_color": "red",
            "quantity": 2,
            "additional": {
                "is_premium": True,
                "is_with_glue": False,
                "is_covering_varnish": True,
            },
            'promo_code':'QQQQQQQQQQQQQQQQQQQQ'
        }
        serializer = OrderItemSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    @tag("orders", "serializers")
    def test_missing_images_validation(self):
        data = {
            "width": "50",
            "height": "30",
            "is_size_with_margin": True,
            "is_divided_into_rolls": False,
            "texture_fk": self.texture.id,
            "service_city": "Kyiv",
            "price": "1000.00",
            "product_fk": self.product.id,
            "crop_image": None,
            "custom_image": None,
            "custom_color": "red",
            "quantity": 2,
            "additional": {
                "is_premium": True,
                "is_with_glue": False,
                "is_covering_varnish": True,
            },
        }
        serializer = OrderItemSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)
        self.assertEqual(
            str(serializer.errors["non_field_errors"][0]),
            "At least one of 'crop_image' or 'custom_image' is required.",
        )

    @tag("orders", "serializers")
    def test_negative_price_validation(self):
        """Test validation error for negative price."""

        crop_image = self.generate_test_image()
        custom_image = self.generate_test_image()
        data = {
            "width": "50",
            "height": "30",
            "is_size_with_margin": True,
            "is_divided_into_rolls": False,
            "texture_fk": self.texture.id,
            "service_city": "Kyiv",
            "price": "-1000.00",
            "product_fk": self.product.id,
            "crop_image": crop_image,
            "custom_image": custom_image,
            "custom_color": "red",
            "quantity": 2,
            "additional": {
                "is_premium": True,
                "is_with_glue": False,
                "is_covering_varnish": True,
            },
        }
        serializer = OrderItemSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("price", serializer.errors)

        self.assertEqual(
            str(serializer.errors["price"][0]), "Price must be greater than zero."
        )

    @tag("orders", "serializers")
    def test_additional_data_inclusion(self):
        """Test additional fields are included correctly."""
        order_item = OrderItemFactory(order_fk=self.order)
        AdditionalFactory(order_item_fk=order_item, is_premium=True)
        serializer = OrderItemSerializer(instance=order_item)
        self.assertIn("additional", serializer.data)
        self.assertEqual(serializer.data["additional"]["is_premium"], True)

    @tag("orders", "serializers")
    def test_invalid_texture_fk(self):
        """Test validation error for invalid texture_fk."""
        crop_image = SimpleUploadedFile(
            name="test_crop.jpg", content=b"fake_image_data", content_type="image/jpeg"
        )
        data = {
            "width": "50",
            "height": "30",
            "is_size_with_margin": True,
            "is_divided_into_rolls": False,
            "texture_fk": 9999,
            "service_city": "Kyiv",
            "price": "1000.00",
            "product_fk": self.product.id,
            "crop_image": crop_image,
            "custom_image": None,
            "custom_color": "red",
            "quantity": 2,
            "additional": {
                "is_premium": True,
                "is_with_glue": False,
                "is_covering_varnish": True,
            },
        }
        serializer = OrderItemSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("texture_fk", serializer.errors)


class OrderOneItemSerializerTestCase(APITestCase):
    def setUp(self):
        self.product = ProductFactory()
        self.valid_data = {
            "product_fk": self.product.id,
        }

    @tag("orders", "serializers")
    def test_valid_data(self):
        serializer = OrderOneItemSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data["product_fk"].id, self.valid_data["product_fk"])

    @tag("orders", "serializers")
    def test_invalid_product_fk(self):
        invalid_data = {"product_fk": 9999}
        serializer = OrderOneItemSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("product_fk", serializer.errors)


    @tag("orders", "serializers")
    def test_serializer_output(self):
        order_item = OrderItemFactory(product_fk=self.product)
        serializer = OrderOneItemSerializer(instance=order_item)
        expected_data = {"product_fk": self.product.id}
        self.assertEqual(serializer.data, expected_data)


class OrderQuickSerializerTestCase(APITestCase):
    def setUp(self):
        self.product = ProductFactory()
        self.order = OrderFactory()
        self.order_item = OrderItemFactory(order_fk=self.order, product_fk=self.product)

        self.valid_data = {
            "metadata": "Some metadata",
            "created_at": "2024-01-01T12:00:00Z",
            "order_items": [
                {"product_fk": self.product.id},
            ],
        }

    @tag("orders", "serializers")
    def test_valid_data(self):
        serializer = OrderQuickSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        validated_data = serializer.validated_data
        self.assertEqual(len(validated_data["order_items"]), 1)
        self.assertEqual(
            validated_data["order_items"][0]["product_fk"].id, self.product.id
        )

    @tag("orders", "serializers")
    def test_missing_order_items(self):
        invalid_data = {
            "metadata": "Some metadata",
            "created_at": "2024-01-01T12:00:00Z",
        }
        serializer = OrderQuickSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("order_items", serializer.errors)
        self.assertEqual(
            str(serializer.errors["order_items"][0]),
            "Це поле обов'язкове.",
        )

    @tag("orders", "serializers")
    def test_invalid_product_fk(self):
        invalid_data = {
            "metadata": "Some metadata",
            "created_at": "2024-01-01T12:00:00Z",
            "order_items": [
                {"product_fk": 9999},
            ],
        }
        serializer = OrderQuickSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("order_items", serializer.errors)
        self.assertIn("product_fk", serializer.errors["order_items"][0])

    @tag("orders", "serializers")
    def test_serializer_output(self):
        serializer = OrderQuickSerializer(instance=self.order)
        self.assertEqual(len(serializer.data["order_items"]), 1)
        self.assertEqual(
            serializer.data["order_items"][0]["product_fk"], self.product.id
        )


class OrderQuickSerializerTestCase(APITestCase):
    def setUp(self):
        self.product = ProductFactory()
        self.order = OrderFactory()
        self.order_item = OrderItemFactory(order_fk=self.order, product_fk=self.product)

        self.valid_data = {
            "metadata": {"some_key": "some_value"},
            "created_at": "2024-01-01T12:00:00Z",
            "order_items": [
                {"product_fk": self.product.id},
            ],
        }

    @tag("orders", "serializers")
    def test_valid_data(self):
        serializer = OrderQuickSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        validated_data = serializer.validated_data
        self.assertEqual(len(validated_data["order_items"]), 1)
        self.assertEqual(
            validated_data["order_items"][0]["product_fk"].id,
            self.product.id,
        )

    @tag("orders", "serializers")
    def test_missing_order_items(self):
        invalid_data = {
            "metadata": {"some_key": "some_value"},
            "created_at": "2024-01-01T12:00:00Z",
        }
        serializer = OrderQuickSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("order_items", serializer.errors)
        self.assertEqual(
            str(serializer.errors["order_items"][0]),
            "This field is required.",
        )

    @tag("orders", "serializers")
    def test_invalid_product_fk(self):
        invalid_data = {
            "metadata": {"some_key": "some_value"},
            "created_at": "2024-01-01T12:00:00Z",
            "order_items": [
                {"product_fk": 9999},
            ],
        }
        serializer = OrderQuickSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("order_items", serializer.errors)
        self.assertIn("product_fk", serializer.errors["order_items"][0])

    @tag("orders", "serializers")
    def test_serializer_output(self):
        serializer = OrderQuickSerializer(instance=self.order)
        self.assertEqual(len(serializer.data["order_items"]), 1)
        self.assertEqual(
            serializer.data["order_items"][0]["product_fk"], self.product.id
        )


class DeliverySerializerTestCase(APITestCase):
    def setUp(self):
        self.valid_data = {
            "delivery_city_np": "Kyiv",
            "delivery_department_np": "123",
        }
        self.invalid_data = {
            "delivery_city_np": "",
            "delivery_department_np": "12345678901234567890",
        }
        self.delivery_instance = DeliveryFactory(
            delivery_city_np="Odesa", delivery_department_np="45"
        )

    @tag("orders", "serializers")
    def test_valid_data(self):
        serializer = DeliverySerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["delivery_city_np"], "Kyiv")
        self.assertEqual(serializer.validated_data["delivery_department_np"], "123")

    @tag("orders", "serializers")
    def test_missing_required_fields(self):
        invalid_data = {}
        serializer = DeliverySerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("delivery_city_np", serializer.errors)
        self.assertIn("delivery_department_np", serializer.errors)
        self.assertEqual(
            str(serializer.errors["delivery_city_np"][0]), "This field is required."
        )
        self.assertEqual(
            str(serializer.errors["delivery_department_np"][0]), "This field is required."
        )

    @tag("orders", "serializers")
    def test_serializer_output(self):
        serializer = DeliverySerializer(instance=self.delivery_instance)
        self.assertEqual(serializer.data["delivery_city_np"], "Odesa")
        self.assertEqual(serializer.data["delivery_department_np"], "45")


class MetadataSerializerTestCase(APITestCase):
    def setUp(self):
        self.valid_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "phone": "+380123456789",
        }
        self.invalid_data = {
            "first_name": "",
            "last_name": "Doe",
            "email": "invalid_email",
            "phone": "12345",
        }

    @tag("orders", "serializers")
    def test_valid_data(self):
        serializer = MetadataSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        validated_data = serializer.validated_data
        self.assertTrue(serializer.is_valid())
        self.assertEqual(validated_data["first_name"], "John")
        self.assertEqual(validated_data["last_name"], "Doe")
        self.assertEqual(validated_data["email"], "john.doe@example.com")
        self.assertEqual(validated_data["phone"], "+380123456789")


class OrderSerializerTestCase(APITestCase):
    def generate_test_image(self, name="test_crop.jpg"):
        image = Image.new("RGB", (10, 10), color="red")
        image_bytes = io.BytesIO()
        image.save(image_bytes, format="JPEG")
        image_bytes.seek(0)
        return SimpleUploadedFile(name=name, content=image_bytes.read(), content_type="image/jpeg")

    def setUp(self):
        self.product = ProductFactory()
        self.order = OrderFactory()
        self.order_item = OrderItemFactory(order_fk=self.order, product_fk=self.product)
        self.delivery = DeliveryFactory()
        self.textures = TextureFactory()
        self.crop_image = self.generate_test_image()
        self.custom_image = self.generate_test_image()

        self.valid_data = {
            "metadata": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "+380123456789",
            },
            "delivery_fk": {
                "delivery_city_np": "Kyiv",
                "delivery_department_np": "123",
            },
            "comment": "Please deliver after 6 PM.",
            "payment_type": "full",
            "created_at": "2024-01-01T12:00:00Z",
            "order_items": [
                {
                    "width": "50",
                    "height": "30",
                    "area": 1500,
                    "is_size_with_margin": True,
                    "is_divided_into_rolls": False,
                    "texture_fk": self.textures.id,
                    "service_city": "Kyiv",
                    "price": "1000.00",
                    "product_fk": self.product.id,
                    "crop_image": self.crop_image,
                    "custom_image": self.custom_image,
                    "custom_color": "red",
                    "quantity": 2,
                    "additional": {
                        "is_premium": True,
                        "is_with_glue": False,
                        "is_covering_varnish": True,
                    },
                }
            ],
        }

    @tag("orders", "serializers")
    def test_valid_data(self):
        serializer = OrderSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        validated_data = serializer.validated_data
        self.assertEqual(validated_data["metadata"]["first_name"], "John")
        self.assertEqual(validated_data["delivery_fk"]["delivery_city_np"], "Kyiv")
        self.assertEqual(validated_data["comment"], "Please deliver after 6 PM.")
        self.assertEqual(len(validated_data["order_items"]), 1)
        self.assertEqual(str(validated_data["order_items"][0]["price"]), "1000.00")

    @tag("orders", "serializers")
    def test_missing_required_fields(self):
        invalid_data = {
            "metadata": {"first_name": "Johm"},
            "delivery_fk": {
                "delivery_department_np": "123",
            },
            "order_items": [
                {
                    "width": "50",
                    "height": "30",
                    "area": 1500,
                    "is_size_with_margin": True,
                    "is_divided_into_rolls": False,
                    "texture_fk": self.textures.id,
                    "service_city": "Kyiv",
                    "price": "1000.00",
                    "product_fk": self.product.id,
                    "crop_image": self.crop_image,
                    "custom_image": self.custom_image,
                    "custom_color": "red",
                    "quantity": 2,
                    "additional": {
                        "is_premium": True,
                        "is_with_glue": False,
                        "is_covering_varnish": True,
                    }
                },
            ],
        }
        serializer = OrderSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("delivery_fk", serializer.errors)

    @tag("orders", "serializers")
    def test_invalid_order_items(self):
        invalid_data = self.valid_data.copy()
        invalid_data["order_items"][0]["price"] = "-1000.00"
        serializer = OrderSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("order_items", serializer.errors)

    @tag("orders", "serializers")
    def test_serializer_output(self):
        serializer = OrderSerializer(instance=self.order)
        self.assertEqual(serializer.data["metadata"]["first_name"], "John")
        self.assertEqual(serializer.data["comment"], self.order.comment)
        self.assertEqual(len(serializer.data["order_items"]), 1)