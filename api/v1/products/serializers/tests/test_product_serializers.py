import factory

from django.contrib.auth import get_user_model
from django.test import tag
from rest_framework.test import APITestCase, APIRequestFactory

from api.v1.products.serializers.product_serializers import (
    ProductSerializer,
    CategorySerializer,
    ProductCategorySerializer,
)
from api.v1.products.factories.product_factories import ProductFactory, CategoryFactory, FavoriteProductFactory


User = get_user_model()


class ProductSerializerTests(APITestCase):
    """
    Tests for ProductSerializer to ensure correct serialization of product data,
    including 'is_favorite' field which indicates if the product is a favorite for the user.
    """

    def setUp(self):
        """
        Sets up the test data, including a user, a product in the 'Electronics' category,
        and an API request factory for simulating requests.
        """
        self.user = User.objects.create_user(username="testuser", password="password")
        self.factory = APIRequestFactory()
        self.category = CategoryFactory(name="Electronics")
        self.product = ProductFactory(category=self.category)

    @tag("products", "serializers")
    def test_product_serializer_data(self):
        """
        Test ProductSerializer returns correct product data.
        """
        request = self.factory.get("/")
        request.user = self.user  # Associate request with test user
        serializer = ProductSerializer(instance=self.product, context={"request": request})
        data = serializer.data
        # Check that serialized data matches product instance attributes
        self.assertEqual(data["id"], self.product.id)
        self.assertEqual(data["name"], self.product.name)
        self.assertEqual(data["slug"], self.product.slug)
        self.assertEqual(data["article"], self.product.article)
        # Ensure 'is_favorite' field is included in serialized data
        self.assertIn("is_favorite", data)

    @tag("products", "serializers")
    def test_product_is_favorite(self):
        """
        Test ProductSerializer correctly identifies favorite product.
        """
        FavoriteProductFactory(user=self.user, product=self.product)  # Make the product a favorite for the user
        request = self.factory.get("/")
        request.user = self.user
        serializer = ProductSerializer(instance=self.product, context={"request": request})
        data = serializer.data
        self.assertTrue(data["is_favorite"])  # Check that 'is_favorite' is True for favorited product

    @tag("products", "serializers")
    def test_product_is_not_favorite(self):
        """
        Test ProductSerializer returns is_favorite as False if not a favorite.
        """
        request = self.factory.get("/")
        request.user = self.user
        serializer = ProductSerializer(instance=self.product, context={"request": request})
        data = serializer.data
        self.assertFalse(data["is_favorite"])  # Check that 'is_favorite' is False if product is not a favorite


class CategorySerializerTests(APITestCase):
    """
    Tests for CategorySerializer to verify category serialization includes child categories.
    """

    def setUp(self):
        """
        Sets up parent and child category for testing nested category relationships.
        """
        self.parent_category = CategoryFactory(name="Electronics")
        self.child_category = CategoryFactory(name="Smartphones", parent=self.parent_category)

    @tag("products", "serializers")
    def test_category_serializer(self):
        """
        Test CategorySerializer includes children categories.
        """
        serializer = CategorySerializer(instance=self.parent_category)
        data = serializer.data
        # Validate that parent category data and nested child category data are serialized correctly
        self.assertEqual(data["id"], self.parent_category.id)
        self.assertEqual(data["name"], self.parent_category.name)
        self.assertEqual(len(data["children"]), 1)  # Ensure there is one child category
        self.assertEqual(data["children"][0]["name"], self.child_category.name)


class ProductCategorySerializerTests(APITestCase):
    """
    Tests for ProductCategorySerializer to ensure product categories are serialized correctly,
    and validation errors are raised appropriately for invalid data.
    """

    def setUp(self):
        """
        Sets up a test category and a test product within that category.
        """
        self.category = CategoryFactory(name="Electronics")
        self.product = ProductFactory(
            category=self.category,
            slug=factory.Faker('slug')
        )

    @tag("products", "serializers")
    def test_product_category_serializer_valid(self):
        """
        Test ProductCategorySerializer with valid data.
        """
        serializer = ProductCategorySerializer(
            data={
                "id": self.product.id,
                "name": self.product.name,
                "slug": f"{self.product.slug}-valid",
                "article": self.product.article,
                "image": None,
                "category_id": self.category.id
            }
        )
        # Ensure the serializer is valid with correct data
        self.assertTrue(serializer.is_valid())

    @tag("products", "serializers")
    def test_product_category_serializer_invalid_category(self):
        """
        Test ProductCategorySerializer raises error with invalid category_id.
        """
        serializer = ProductCategorySerializer(
            data={
                "id": self.product.id,
                "name": self.product.name,
                "slug": f"{self.product.slug}-invalid-category",
                "article": self.product.article,
                "image": None,
                "category_id": 1  # Invalid category_id that does not exist
            }
        )
        # Verify serializer validation fails with an invalid category_id
        self.assertFalse(serializer.is_valid())
        self.assertIn("category_id", serializer.errors)  # Ensure 'category_id' error is raised

    @tag("products", "serializers")
    def test_product_category_serializer_invalid_product(self):
        """
        Test ProductCategorySerializer raises error with invalid product id.
        """
        serializer = ProductCategorySerializer(
            data={
                "id": 999,  # Invalid product ID that does not exist
                "name": self.product.name,
                "slug": f"{self.product.slug}-invalid-product",
                "article": self.product.article,
                "image": None,
                "category_id": self.category.id
            }
        )
        # Ensure serializer validation fails with an invalid product ID
        self.assertFalse(serializer.is_valid())
        self.assertIn("id", serializer.errors)  # Check that 'id' error is raised
