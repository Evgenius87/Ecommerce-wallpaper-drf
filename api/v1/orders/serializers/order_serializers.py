"""Serializers for handling order-related data in the ArtDealer project.

This module defines serializers for managing orders, order items, deliveries, and
associated metadata. These serializers handle validation, data conversion, and
custom processing to ensure correct data flow between the API and the database.

Serializers:
    - AdditionalSerializer: Handles additional order item attributes.
    - OrderItemSerializer: Handles order items with custom validation.
    - OrderOneItemSerializer: Minimal serializer for quick orders.
    - OrderQuickSerializer: Serializer for creating quick orders.
    - DeliverySerializer: Handles delivery-related data.
    - MetadataSerializer: Handles user metadata included in orders.
    - OrderSerializer: Full order serializer with nested relations.

Example:
    Sample payload for creating an order:

    {
        "metadata": {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "phone": "+380991234567"
        },
        "delivery_fk": {
            "delivery_city_np": "Kyiv",
            "delivery_department_np": "№1"
        },
        "comment": "Please deliver in the morning",
        "payment_type": "cash",
        "order_items": [
            {
                "width": 100,
                "height": 200,
                "area": 20,
                "is_size_with_margin": true,
                "is_divided_into_rolls": false,
                "texture_fk": 1,
                "service_city": "Kyiv",
                "price": "1500.00",
                "product_fk": 10,
                "additional": {
                    "is_premium": false,
                    "is_with_glue": true,
                    "is_covering_varnish": false
                },
                "promo_code"
            }
        ]
    }
"""
from drf_spectacular.utils import  extend_schema_serializer, OpenApiExample
from rest_framework import serializers

from api.v1.orders.models.models import Additional, Order, OrderItem
from api.v1.orders.models.models import Delivery
from api.v1.users.models.models import User
from api.v1.promocodes.models.models import PromoCode
from api.v1.promocodes.factories.promocodes_factory import PromoCodeFactory


@extend_schema_serializer(
    examples=[
        {
            'name': 'Default',
            'value': {
                'is_premium': False,
                'is_with_glue': False,
                'is_covering_varnish': False,
            },
            'summary': 'Default additional options'
        },
        {
            'name': 'Premium',
            'value': {
                'is_premium': True,
                'is_with_glue': True,
                'is_covering_varnish': True,
            },
            'summary': 'All additional options enabled'
        }
    ],
)
class AdditionalSerializer(serializers.ModelSerializer):
    """
    Serializer for additional order item options such as premium features.
    """

    class Meta:
        model = Additional
        fields = ["is_premium", "is_with_glue", "is_covering_varnish"]


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            'Basic Order Item',
            value={
                "width": "100",
                "height": "150",
                "area": "15000",
                "is_size_with_margin": False,
                "is_divided_into_rolls": False,
                "texture_fk": 1,
                "service_city": "Kyiv",
                "price": "299.99",
                "product_fk": 1,
                "crop_image": None,
                "custom_image": "image_data.jpg",
                "custom_color": None,
                "quantity": 1,
                "additional": {
                    "is_premium": False,
                    "is_with_glue": False,
                    "is_covering_varnish": False
                }
            },
            summary="Example of a basic order item with custom image"
        ),
        OpenApiExample(
            'Premium Order Item',
            value={
                "width": "200",
                "height": "300",
                "area": "60000",
                "is_size_with_margin": True,
                "is_divided_into_rolls": True,
                "texture_fk": 2,
                "service_city": "Lviv",
                "price": "599.99",
                "product_fk": 2,
                "crop_image": "crop_image.jpg",
                "custom_image": None,
                "custom_color": "#FF5733",
                "quantity": 2,
                "additional": {
                    "is_premium": True,
                    "is_with_glue": True,
                    "is_covering_varnish": True
                }
            },
            summary="Example of a premium order item with crop image"
        )
    ],
    component_name="OrderItem"
)
class OrderItemSerializer(serializers.ModelSerializer):
    """
    Serializer for handling order items, including custom image conversion and validation.
    """
    additional = AdditionalSerializer()
    crop_image = serializers.ImageField(required=False, allow_null=True)
    custom_image = serializers.ImageField(required=False, allow_null=True)
    promo_code = serializers.CharField(write_only=True, required=False)
    texture_name = serializers.SerializerMethodField()
    product_name = serializers.SerializerMethodField()
    product_article = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            "width",
            "height",
            "area",
            "is_size_with_margin",
            "is_divided_into_rolls",
            "texture_fk",
            "texture_name",
            "service_city",
            "price",
            "product_fk",
            "product_name",
            "product_article",
            "crop_image",
            "custom_image",
            "custom_color",
            "quantity",
            "additional",
            "promo_code",
        ]

    def get_texture_name(self, obj):

        if hasattr(obj, 'texture_fk') and obj.texture_fk:
            return obj.texture_fk.name
        return None

    def get_product_name(self, obj):

        if hasattr(obj, "product_fk") and obj.product_fk:
            return obj.product_fk.name
        return None

    def get_product_article(self, obj):

        if hasattr(obj, "product_fk") and obj.product_fk:
            return obj.product_fk.article
        return None

    def validate(self, attrs):
        """
        Validate the order item, ensuring that the price is greater than zero.
        """
        validated_price = attrs.get("price", None)
        if validated_price is not None and validated_price <= 0:
            raise serializers.ValidationError({"price": "Price must be greater than zero."})

        if attrs.get("crop_image") is None and attrs.get("custom_image") is None:
            raise serializers.ValidationError(
                "At least one of 'crop_image' or 'custom_image' is required."
            )
        return attrs


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            'Single Product Order Item',
            value={
                "product_fk": 1
            },
            summary="Basic product reference"
        )
    ],
    component_name="OrderOneItem"
)
class OrderOneItemSerializer(serializers.ModelSerializer):
    """
    Minimal serializer for quick orders with only product reference.
    """

    class Meta:
        model = OrderItem
        fields = ["product_fk"]


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            'Quick Order',
            value={
                "metadata": {
                    "source": "mobile_app",
                    "version": "1.0.0"
                },
                "created_at": "2024-02-22T10:00:00Z",
                "order_items": [
                    {"product_fk": 1},
                    {"product_fk": 2}
                ]
            },
            summary="Example quick order with multiple items"
        )
    ],
    component_name="OrderQuick"
)
class OrderQuickSerializer(serializers.ModelSerializer):
    """
    Serializer for quick orders with simplified structure.
    """

    order_items = OrderOneItemSerializer(many=True)

    class Meta:
        model = Order
        fields = [
            "metadata",
            "created_at",
            "order_items",
        ]


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            'Delivery Details',
            value={
                "delivery_city_np": "Kyiv",
                "delivery_department_np": "№42"
            },
            summary="Standard delivery information"
        ),
        OpenApiExample(
            'Detailed Address',
            value={
                "delivery_city_np": "Lviv",
                "delivery_department_np": "Відділення №15, вул. Шевченка"
            },
            summary="Delivery with detailed department information"
        )
    ],
    component_name="Delivery"
)
class DeliverySerializer(serializers.ModelSerializer):
    """
    Serializer for handling delivery-related information.
    """

    class Meta:
        model = Delivery
        fields = [
            "delivery_city_np",
            "delivery_department_np",
        ]


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            'Full User Details',
            value={
                "first_name": "Олександр",
                "last_name": "Петренко",
                "email": "oleksandr.p@example.com",
                "phone": "+380501234567"
            },
            summary="Complete user metadata"
        ),
        OpenApiExample(
            'Minimal User Details',
            value={
                "first_name": "Іван",
                "last_name": "Коваленко",
                "email": "ivan.k@example.com",
                "phone": "+380679876543"
            },
            summary="Basic user contact information"
        )
    ],
    component_name="UserMetadata"
)
class MetadataSerializer(serializers.ModelSerializer):
    """
    Serializer for handling user metadata such as name, email, and phone.
    """

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
        ]


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            'Complete Order',
            value={
                "metadata": {
                    "first_name": "Олександр",
                    "last_name": "Петренко",
                    "email": "oleksandr.p@example.com",
                    "phone": "+380501234567"
                },
                "delivery_fk": {
                    "delivery_city_np": "Kyiv",
                    "delivery_department_np": "№42"
                },
                "comment": "Потрібна додаткова упаковка",
                "payment_type": "full",
                "promo_code": "SAVE20",
                "created_at": "2024-02-22T14:30:00Z",
                "order_items": [
                    {
                        "width": "100",
                        "height": "150",
                        "area": "15000",
                        "is_size_with_margin": False,
                        "is_divided_into_rolls": False,
                        "texture_fk": 1,
                        "service_city": "Kyiv",
                        "price": "299.99",
                        "product_fk": 1,
                        "crop_image": None,
                        "custom_image": {
                            "id": 1,
                            "name": "my_photo",
                            "type": "png",
                            "url": "https://fyiuoxfid.supabase.co/storage/v1/object/public/ArtPet_bucket/90197332.png?",
                            "size": 776026,
                            "uploaded_at": "2025-04-01T13:26:07.537957+03:00",
                            "updated_at": "2025-04-01T13:26:07.537957+03:00"
                          },
                        "custom_color": None,
                        "quantity": 1,
                        "additional": {
                            "is_premium": True,
                            "is_with_glue": False,
                            "is_covering_varnish": True
                        }
                    }
                ]
            },
            summary="Full order with all details"
        )
    ],
    component_name="Order"
)
class OrderSerializer(serializers.ModelSerializer):
    """
    Full serializer for orders with nested items and metadata.
    """

    order_items = OrderItemSerializer(many=True)
    metadata = MetadataSerializer()
    delivery_fk = DeliverySerializer()
    promo_code = serializers.CharField(write_only=True, required=False, allow_blank=True)
    promo_code_fk = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "metadata",
            "delivery_fk",
            "comment",
            "payment_type",
            "promo_code",
            "promo_code_fk",
            "created_at",
            "order_items",
            "order_price",
            "promocode_discount",
            "total_price"
        ]

