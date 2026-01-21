from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIRequestFactory
from rest_framework.response import responses

from api.v1.products.models.models import Products, FavoriteProducts, Categories
from api.v1.images.models.models import Images
from api.v1.products.serializers.product_serializers import ProductSerializer, FavoriteProductSerializer
from api.v1.users.factories.users_factory import UserFactory
from api.v1.products.factories.product_factories import ProductFactory

User = get_user_model()

class ProductSerializerTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.category = Categories.objects.create(name="Test Category")
        self.image = Images.objects.create(
            name="test-image",
            url="https://example.com/test.jpg"
        )
        self.product = Products.objects.create(
            name="Test Product",
            slug="test-product",
            article="12345",
            image=self.image,
            category=self.category,
        )
        self.factory = APIRequestFactory()

    def test_product_serializer_with_favorite(self):
        """Test ProductSerializer to check is_favorite field when user is authenticated."""
        FavoriteProducts.objects.create(user=self.user, product=self.product)
        request = self.factory.get("/products/")
        request.user = self.user 

        serializer = ProductSerializer(instance=self.product, context={"request": request})
        self.assertTrue(serializer.data["is_favorite"])  

    def test_product_serializer_without_favorite(self):
        """Test ProductSerializer to check is_favorite field when product is not favorited."""
        request = self.factory.get("/products/")
        request.user = self.user

        serializer = ProductSerializer(instance=self.product, context={"request": request})
        self.assertFalse(serializer.data["is_favorite"])  

class FavoriteProductSerializerTestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.image = Images.objects.create(
            name="test-image",
            url="https://example.com/test.jpg"
        )
        self.category = Categories.objects.create(
            name="Test Category"
        )
        self.product = Products.objects.create(
            name="Test Product",
            slug="test-product",
            article="12345",
            image=self.image,
            category=self.category
        )
        self.factory = APIRequestFactory()

    def test_favorite_product_serializer(self):
        """Test FavoriteProductSerializer to ensure it correctly assigns user."""
        request = self.factory.post("/favorites/")
        request.user = self.user

        data = {"product_id": self.product.id}
        serializer = FavoriteProductSerializer(data=data, context={"request": request})
        self.assertTrue(serializer.is_valid())
        favorite_product = serializer.save()
        self.assertEqual(favorite_product.user, self.user)
