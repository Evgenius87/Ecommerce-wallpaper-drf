"""Serializers for the Products module in the ArtDealer project.

This module defines serializers for handling product-related data, including 
product details, favorite products, and category structures. The serializers 
manage data transformation and validation for API interactions.

Serializers:
    - ProductSerializer: Handles serialization of product details.
    - FavoriteProductSerializer: Manages user favorite product interactions.
    - CategorySerializer: Handles category data with nested child categories.
    - ProductCategorySerializer: Serializes product data with category references.

Example Usage:
    # Serialize product data
    product = Products.objects.first()
    serializer = ProductSerializer(product)
    print(serializer.data)

    # Add a product to favorites
    data = {"product": product.id}
    serializer = FavoriteProductSerializer(data=data, context={"request": request})
    if serializer.is_valid():
        serializer.save()

"""
from drf_spectacular.utils import extend_schema_serializer, OpenApiExample
from rest_framework import serializers

from api.v1.products.models.models import Categories, FavoriteProducts, Products
from api.v1.images.serializers.images_serializer import ImagesSerializer


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            name="Product example",
            description="Detailed product description with colors and favorite status.",
            value={
                "id": 1,
                "name": "Abstract picture",
                "slug": "abstract-painting-2025",
                "article": "6CM6R",
                "image": {
                            "id": 1,
                            "name": "my_photo",
                            "type": "png",
                            "url": "https://fyiuoxfid.supabase.co/storage/v1/object/public/ArtPet_bucket/90197332.png?",
                            "size": 776026,
                            "uploaded_at": "2025-04-01T13:26:07.537957+03:00",
                            "updated_at": "2025-04-01T13:26:07.537957+03:00"
                          },
                "is_favorite": True,
                "colors": ["#000000", "#FFFFFF"],
            },
            response_only=True,
        ),
    ]
)
class ProductSerializer(serializers.ModelSerializer):
    """
    Serializer for handling product data, including favorite status.
    """
     
    is_favorite  = serializers.SerializerMethodField()
    image = ImagesSerializer(read_only=True)

    class Meta:
        model = Products
        fields = ["id", "name", "slug", "article", "image", "is_favorite", "colors"]

    def get_is_favorite(self, product_id):
        """Check if the product is marked as favorite by the authenticated user.

        Args:
            product_id (Products): The product instance.

        Returns:
            bool: True if the product is a favorite, False otherwise.
        """
        return (
            self.context["request"].user.is_authenticated
            and FavoriteProducts.objects.filter(
                user=self.context["request"].user, product=product_id
            ).exists()
        )


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            name="Favorite Product Example (Response)",
            description="Example response showing full product object with favorite ID.",
            value={
                "id": 1,
                "product": {
                    "id": 10,
                    "name": "Abstract Painting",
                    "slug": "abstract-painting-2025",
                    "article": "6CM6R",
                    "image": {...},
                    "is_favorite": True,
                    "is_favorite_id": 4,  # Додано поле is_favorite_id
                    "colors": ["#000000", "#FFFFFF"]
                }
            },
            response_only=True,
        ),
    ]
)
class FavoriteProductSerializer(serializers.ModelSerializer):
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Products.objects.all(), write_only=True, source="product"
    )

    class Meta:
        model = FavoriteProducts
        fields = ["id", "user", "product", "product_id"]


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            name="Category Example",
            description="Example of a category with nested child categories.",
            value={
                "id": 1,
                "name": "Paintings",
                "children": [
                    {
                        "id": 2,
                        "name": "Modern Art",
                        "children": []
                    }
                ]
            },
            response_only=True,
        )
    ]
)
class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for handling category data, including nested child categories.
    """

    children = serializers.SerializerMethodField()

    class Meta:
        model = Categories
        fields = [
            "id",
            "name",
            "children",
        ]
        depth = 2

    @staticmethod
    def get_children(obj):
        """Retrieve child categories of the current category.

        Args:
            obj (Categories): The category instance.

        Returns:
            list: A serialized list of child categories.
        """
        children = obj.get_children()
        serializer = CategorySerializer(children, many=True)
        return serializer.data


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            name="Product Category Example",
            description="Example of a product with category relationship.",
            value={
                "id": 1,
                "name": "Abstract Painting",
                "slug": "abstract-painting",
                "article": "6CM6R",
                "image": {
                            "id": 1,
                            "name": "my_photo",
                            "type": "png",
                            "url": "https://fyiuoxfid.supabase.co/storage/v1/object/public/ArtPet_bucket/90197332.png?",
                            "size": 776026,
                            "uploaded_at": "2025-04-01T13:26:07.537957+03:00",
                            "updated_at": "2025-04-01T13:26:07.537957+03:00"
                          },
                "category_id": 2
            },
            response_only=True,
        )
    ]
)
class ProductCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for handling products with category relationships.
    """

    category_id = serializers.IntegerField()
    id = serializers.IntegerField()

    class Meta:
        model = Products
        fields = ["id", "name", "slug", "article", "image", "category_id"]

    def validate(self, attrs):
        """Validate that the referenced category and product exist.

        Args:
            attrs (dict): The input data containing product and category IDs.

        Raises:
            serializers.ValidationError: If category or product does not exist.

        Returns:
            dict: Validated data.
        """
        if not Categories.objects.filter(id=attrs["category_id"]).exists():
            raise serializers.ValidationError(
                {"category_id": "Category does not exist"}
            )

        if not self.Meta.model.objects.filter(id=attrs["id"]).exists():
            raise serializers.ValidationError({"id": "Product does not exist"})

        return attrs
