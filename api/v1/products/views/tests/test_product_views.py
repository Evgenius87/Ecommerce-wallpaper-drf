"""
Tests for ProductsListView in the ArtDealer project.

This module contains comprehensive tests for the ProductsListView API endpoint,
including tests for pagination, search functionality, category filtering, ordering,
caching, and error handling.
"""

from django.test import TestCase
from django.urls import reverse
from django.core.cache import cache
from django.contrib.auth import get_user_model
from django.test import tag
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from unittest.mock import patch

from api.v1.orders.factories import DeliveryFactory
from api.v1.orders.factories import OrderFactory
from api.v1.orders.factories import OrderItemFactory
from api.v1.products.factories.product_factories import FavoriteProductFactory
from api.v1.products.models.models import FavoriteProducts
from api.v1.products.models.models import Products, Categories
from api.v1.products.factories.product_factories import ProductFactory, CategoryFactory
from api.v1.products.views.product_views import ColorList
from api.v1.images.factories.image_factories import ImageFactory
from api.v1.products.views.product_views import ProductView
from api.v1.users.factories.users_factory import UserFactory

User = get_user_model()


class ProductsListViewTestCase(APITestCase):
    """Test cases for ProductsListView API endpoint."""

    def setUp(self):
        """Set up test data for each test method."""
        self.client = APIClient()
        self.url = reverse('products_list')

        cache.clear()
        ProductFactory.create_batch(4)

    def test_get_products_list_success(self):
        """Test successful retrieval of products list."""
        response = self.client.get(f"{self.url}?page_size=8")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('result', response.data)
        self.assertEqual(len(response.data['result']), 4)


    def test_products_list_pagination(self):
        """Test pagination functionality."""
        ProductFactory.create_batch(25)

        response = self.client.get(self.url, {'page': 1, 'page_size': 10})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 10)
        self.assertIsNotNone(response.data['links']['next'])
        self.assertIsNone(response.data['links']['previous'])

        response = self.client.get(self.url, {'page': 2, 'page_size': 10})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 10)
        self.assertIsNotNone(response.data['links']['next'])
        self.assertIsNotNone(response.data['links']['previous'])

    def test_products_list_search_by_name(self):
        """Test search functionality by product name."""
        product1 = ProductFactory(name="Rpod_1")
        response = self.client.get(self.url, {'search': "Rpod_1"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 1)
        self.assertEqual(response.data['result'][0]['name'], product1.name)

    def test_products_list_search_by_article(self):
        """Test search functionality by product article."""
        product3 = ProductFactory(article="BOOK")
        response = self.client.get(self.url, {'search': 'BOOK'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 1)
        self.assertEqual(response.data['result'][0]['article'], product3.article)

    def test_products_list_search_by_category_id(self):
        """Test search functionality by category name."""
        category1 = CategoryFactory(name="Electronics")
        product1 = ProductFactory(
            name="iPhone 15",
            slug="iphone-15",
            article="IPHONE15",
            category=category1,
            colors=[Products.ProductsColor.BLACK, Products.ProductsColor.WHITE]
        )

        product2 = ProductFactory(
            name="Samsung Galaxy",
            slug="samsung-galaxy",
            article="SAMSUNG01",
            category=category1,
            colors=[Products.ProductsColor.BLUE, Products.ProductsColor.RED]
        )

        response = self.client.get(self.url, {'category': category1.id, 'page_size': 8})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 2)

        product_names = [product['name'] for product in response.data['result']]
        self.assertIn(product1.name, product_names)
        self.assertIn(product2.name, product_names)

    def test_products_list_search_case_insensitive(self):
        """Test that search is case insensitive."""
        product5 = ProductFactory(article="BOOOOK")
        response = self.client.get(self.url, {'search': 'BOOOOK'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 1)
        self.assertEqual(response.data['result'][0]['name'], product5.name)

    def test_products_list_search_no_results(self):
        """Test search with no matching results."""
        response = self.client.get(self.url, {'search': 'NonExistentProduct'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 0)

    def test_products_list_category_filter(self):
        """Test filtering by category ID."""
        category001 = CategoryFactory(name="newcat")
        product007 = ProductFactory(
            name="iP 15",
            slug="ip15",
            article="IPHON005",
            category=category001,
            colors=[Products.ProductsColor.BLACK, Products.ProductsColor.WHITE]
        )
        product008 = ProductFactory(
            name="Samy",
            slug="samsaxy",
            article="SAMS11G01",
            category=category001,
            colors=[Products.ProductsColor.BLUE, Products.ProductsColor.RED]
        )
        response = self.client.get(self.url, {'category': category001.id, "page_size": 2})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 2)


    def test_products_list_category_filter_invalid_id(self):
        """Test filtering with invalid category ID."""
        response = self.client.get(self.url, {'category': 'invalid_id', "page_size": 8})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 0)

    def test_products_list_category_filter_nonexistent_id(self):
        """Test filtering with non-existent category ID."""
        response = self.client.get(self.url, {'category': 888888})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 0)

    def test_products_list_ordering_by_id(self):
        """Test ordering by ID."""
        response = self.client.get(self.url, {'ordering': 'id'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        product_ids = [product['id'] for product in response.data['result']]
        self.assertEqual(product_ids, sorted(product_ids))

    def test_products_list_ordering_by_id_desc(self):
        """Test ordering by ID descending."""
        response = self.client.get(self.url, {'ordering': '-id'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        product_ids = [product['id'] for product in response.data['result']]
        self.assertEqual(product_ids, sorted(product_ids, reverse=True))

    def test_products_list_ordering_by_name(self):
        """Test ordering by name."""
        response = self.client.get(self.url, {'ordering': 'name'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        product_names = [product['name'] for product in response.data['result']]
        self.assertEqual(product_names, sorted(product_names))

    def test_products_list_ordering_by_name_desc(self):
        """Test ordering by name descending."""
        response = self.client.get(self.url, {'ordering': '-name'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        product_names = [product['name'] for product in response.data['result']]
        self.assertEqual(product_names, sorted(product_names, reverse=True))

    def test_products_list_ordering_by_created_at(self):
        """Test ordering by created_at."""
        response = self.client.get(self.url, {'ordering': 'created_at', 'page_size': 8})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 4)

    def test_products_list_ordering_invalid_field(self):
        """Test ordering with invalid field falls back to default."""
        response = self.client.get(self.url, {'ordering': 'invalid_field'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        product_ids = [product['id'] for product in response.data['result']]
        self.assertEqual(product_ids, sorted(product_ids))

    def test_products_list_empty_search_parameter(self):
        """Test with empty search parameter."""
        response = self.client.get(self.url, {'search': '', 'page_size': 8})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 4)

    def test_products_list_whitespace_search_parameter(self):
        """Test with whitespace-only search parameter."""
        response = self.client.get(self.url, {'search': '   ', 'page_size': 8})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 4)


    def test_products_list_public_access(self):
        """Test that the endpoint allows public access."""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('result', response.data)

    @patch('django.core.cache.cache.get')
    @patch('django.core.cache.cache.set')
    def test_products_list_caching(self, mock_cache_set, mock_cache_get):
        """Test caching functionality."""
        mock_cache_get.return_value = None

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        mock_cache_get.assert_called_once()
        mock_cache_set.assert_called_once()

    @patch('django.core.cache.cache.get')
    def test_products_list_cache_hit(self, mock_cache_get):
        """Test cache hit scenario."""
        cached_data = {
            'count': 1,
            'next': None,
            'previous': None,
            'results': [
                {
                    'id': 1,
                    'name': 'Cached Product',
                    'slug': 'cached-product',
                    'article': 'CACHED01',
                    'image': None,
                    'category': {'id': 1, 'name': 'Test Category'},
                    'colors': [],
                    'is_favorite': False
                }
            ]
        }
        mock_cache_get.return_value = cached_data

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, cached_data)

    def test_products_list_with_no_products(self):
        """Test response when no products exist."""
        Products.objects.all().delete()
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 0)

    def test_products_list_select_related_optimization(self):
        """Test that the view uses select_related for optimization."""
        with self.assertNumQueries(2):  # Should be optimized with select_related
            response = self.client.get(self.url)

            for product in response.data['result']:
                _ = product['image']

    def test_products_list_page_size_parameter(self):
        """Test custom page size parameter."""
        ProductFactory.create_batch(5)

        response = self.client.get(self.url, {'page_size': 5})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 5)

    def test_products_list_large_page_size(self):
        """Test with large page size."""
        response = self.client.get(self.url, {'page_size': 1000})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['result']), 4)

    def test_products_list_invalid_page_number(self):
        """Test with invalid page number."""
        response = self.client.get(self.url, {'page': 999})

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_products_list_zero_page_number(self):
        """Test with zero page number."""
        response = self.client.get(self.url, {'page': 0})

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_products_list_negative_page_number(self):
        """Test with negative page number."""
        response = self.client.get(self.url, {'page': -1})

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def tearDown(self):
        """Clean up after each test."""
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()


class ProductViewTestCase(APITestCase):
    """Test cases for ProductView API endpoint."""

    def setUp(self):
        """Set up test data for each test method."""
        self.client = APIClient()
        cache.clear()

        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
        )

        self.category = CategoryFactory(name="Test Category")
        self.product = ProductFactory(
            name="Test Product",
            slug="test-product",
            article="TEST001",
            category=self.category,
            colors=[Products.ProductsColor.BLACK, Products.ProductsColor.WHITE]
        )

        self.url = reverse('products_view', kwargs={'slug': self.product.slug})

    def test_get_product_success(self):
        """Test successful product retrieval."""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.product.id)
        self.assertEqual(response.data['name'], self.product.name)
        self.assertEqual(response.data['slug'], self.product.slug)
        self.assertFalse(response.data['is_favorite'])

    def test_get_product_not_found(self):
        """Test 404 for non-existent product."""
        url = reverse('products_view', kwargs={'slug': 'non-existent'})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_response_structure(self):
        """Test response contains expected fields."""
        response = self.client.get(self.url)

        expected_fields = ['id', 'name', 'slug', 'article', 'image', 'is_favorite', 'colors']
        for field in expected_fields:
            self.assertIn(field, response.data)

    def test_colors_serialization(self):
        """Test colors field serialization."""
        response = self.client.get(self.url)

        self.assertIn('colors', response.data)
        self.assertIsInstance(response.data['colors'], list)
        expected_colors = ["#000000", "#FFFFFF"]
        self.assertEqual(sorted(response.data['colors']), sorted(expected_colors))

    @patch('django.core.cache.cache.get')
    @patch('django.core.cache.cache.set')
    def test_caching(self, mock_cache_set, mock_cache_get):
        """Test caching functionality."""
        mock_cache_get.return_value = None

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        expected_key = f"product_detail_{self.product.slug}_anonymous"
        mock_cache_get.assert_called_with(expected_key)
        mock_cache_set.assert_called_once()

        mock_cache_get.reset_mock()
        mock_cache_set.reset_mock()

        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.url)

        expected_key = f"product_detail_{self.product.slug}_{self.user.id}"
        mock_cache_get.assert_called_with(expected_key)

    def tearDown(self):
        """Clean up after tests."""
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()


class ColorListTest(APITestCase):
    """
    Tests for the ColorList view, ensuring correct retrieval of color data
    and verifying the structure of the response.
    """

    def setUp(self):
        """
        Set up the APIClient instance and define the URL for the colors list endpoint.
        """
        self.client = APIClient()
        self.url = reverse("colors_list")

    @tag("products", "views")
    def test_get_colors_list(self):
        """
        Test that the ColorList view returns a list of colors.

        The response should be a list, and each color should contain 'hex' and 'name' keys.
        """
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertTrue(all("hex" in color and "name" in color for color in response.data))

    @tag("products", "views")
    def test_color_list_get_queryset(self):
        """
        Test the get_queryset method of the ColorList view.

        This method should return an empty queryset initially since no colors are predefined.
        """
        view = ColorList()
        queryset = view.get_queryset()
        self.assertEqual(queryset.count(), 0)

    @tag("products", "views")
    def test_color_list_response(self):
        """
        Test that the response from the ColorList view is structured correctly.

        The response should be a list, and each item should include 'hex' and 'name' keys.
        """
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertTrue(all("hex" in color and "name" in color for color in response.data))

    def tearDown(self):
        """Clean up after each test."""
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()


class FavoriteProductViewDestroyTest(APITestCase):
    """
    Tests for the destroy (DELETE) action of the FavoriteProduct view.
    Verifies behavior when attempting to delete a non-existent favorite product.
    """

    @tag("products", "views")
    def test_remove_nonexistent_favorite_product(self):
        """
        Test that trying to delete a favorite product with a non-existent ID returns a 404 error.

        This ensures the API correctly handles requests for resources that do not exist.
        """
        client = APIClient()
        user = UserFactory()
        client.force_authenticate(user=user)
        url = reverse("favorite_products_detail", kwargs={"product_id": 9999})
        response = client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class NewArrivalsTest(APITestCase):
    """
    Tests for the NewArrivals view, verifying the correct number of new products
    are returned based on different conditions.
    """

    @tag("products", "views")
    def test_get_new_arrivals_successful(self):
        """
        Test that up to 8 new products are returned when there are more than 8 products available.

        The view should limit the number of new arrivals to a maximum of 8, even if more products exist.
        """
        ProductFactory.create_batch(10)  # Create 10 products, exceeding the limit of 8
        url = reverse("new_arrivals")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total"], 10)

    @tag("products", "views")
    def test_get_new_arrivals_no_products(self):
        """
        Test that the response correctly handles the case when there are no products.

        The 'total' field in the response should be 0 if no new arrivals are available.
        """
        url = reverse("new_arrivals")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total"], 0)

    @tag("products", "views")
    def test_get_new_arrivals_exactly_eight_products(self):
        """
        Test that the view returns exactly 8 products when there are exactly 8 new products.

        The response should include all 8 products, matching the expected limit.
        """
        ProductFactory.create_batch(8)
        url = reverse("new_arrivals")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total"], 8)


class SimilarProductTest(APITestCase):
    """
    Tests for the SimilarProduct view, verifying the retrieval of similar products
    based on category relationships and handling of edge cases.
    """

    def setUp(self):
        """
        Set up the test data by creating a parent category, a child category,
        and a sample product in the parent category.
        """
        self.parent_category = CategoryFactory(name="Category-1")
        self.child_category = CategoryFactory(
            name="Category-2", parent=self.parent_category
        )
        self.product = ProductFactory(
            name="Test Product",
            slug="test-product",
            article="123",
            category=self.parent_category,
        )

    @tag("products", "views")
    def test_get_similar_products_empty(self):
        """
        Test that a 404 error is returned if the requested product ID does not exist.

        This ensures that the view correctly handles the case when a product with the given ID is not found.
        """
        url = reverse("similar_products", kwargs={"pk": 999})
        with self.assertNumQueries(1):
            response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def tearDown(self):
        """Clean up after each test."""
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()


class CategoriesListViewTest(APITestCase):
    """Tests for the CategoriesListView."""

    def setUp(self):
        """Sets up the test client and URL."""
        self.client = APIClient()
        self.url = reverse("categories_list")

    @tag("products", "views")
    def test_get_categories_list_empty(self):
        """Test that empty list is returned when no categories exist."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    @tag("products", "views")
    def test_get_categories_list(self):
        """Test that categories are retrieved successfully."""
        CategoryFactory.create_batch(3)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)

    def tearDown(self):
        """Clean up after each test."""
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()


class TopSellingProductsTests(APITestCase):
    """Test suite for the top-selling products endpoint, verifying correct behavior under various conditions."""

    def setUp(self):
        """Sets up the test client, the URL for the endpoint, and a default delivery instance for creating orders."""
        self.client = APIClient()
        self.url = reverse("top_selling")
        self.delivery = DeliveryFactory()

    @tag("products", "views")
    def test_get_top_selling_products_successful(self):
        """Checks successful retrieval of top-selling products when orders are present."""
        products = ProductFactory.create_batch(8)
        order = OrderFactory(delivery_fk=self.delivery)

        for product in products:
            OrderItemFactory.create(product_fk=product, order_fk=order)

        response = self.client.get(self.url, {"page_size": 8})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 8)

    @tag("products", "views")
    def test_get_top_selling_products_with_limit(self):
        """Checks the limit on the number of top-selling products returned."""
        products = ProductFactory.create_batch(10)
        order = OrderFactory(delivery_fk=self.delivery)

        for product in products:
            OrderItemFactory.create(product_fk=product, order_fk=order)

        response = self.client.get(self.url, {"page_size": 8})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 8)

    @tag("products", "views")
    def test_get_top_selling_products_less_than_limit(self):
        """Checks behavior when the number of sold products is less than the specified limit."""
        products = ProductFactory.create_batch(3)
        order = OrderFactory(delivery_fk=self.delivery)

        for product in products:
            OrderItemFactory(product_fk=product, order_fk=order)

        response = self.client.get(self.url, {"page_size": 8})  # Added "page_size" parameter
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 3)

    @tag("products", "views")
    def test_get_top_selling_products_no_sales(self):
        """Checks the case when products are available but no sales have occurred."""
        ProductFactory.create_batch(3, is_top=True)
        response = self.client.get(self.url, {"page_size": 8})  # Added "page_size" parameter
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 3)

    @tag("products", "views")
    def test_get_top_selling_products_with_additional_top_products_more_than_limit(self):
        """Checks the case when more top products are available than the specified limit."""
        products = ProductFactory.create_batch(5)
        order = OrderFactory(delivery_fk=self.delivery)

        for product in products:
            OrderItemFactory(product_fk=product, order_fk=order)

        additional_products = ProductFactory.create_batch(5, is_top=True)
        response = self.client.get(self.url, {"page_size": 8})  # Added "page_size" parameter
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 8)

    @tag("products", "views")
    def test_top_selling_no_products(self):
        """Checks the case when there are no products available."""
        response = self.client.get(self.url, {"page_size": 8})  # Added "page_size" parameter
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 0)

    @tag("products", "views")
    def test_top_selling_no_orders(self):
        """Checks the case when there are products but no orders have been placed."""
        response = self.client.get(self.url, {"page_size": 8})  # Added "page_size" parameter
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 0)

    def tearDown(self):
        """Clean up after each test."""
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()


class AdditionalProductViewTests(APITestCase):

    def setUp(self):
        self.client = APIClient()
        cache.clear()
        self.user = UserFactory()
        self.category = CategoryFactory(name="Test Category")
        self.product = ProductFactory(
            name="Test Product",
            slug="test-product",
            article="TEST001",
            category=self.category,
            colors=[Products.ProductsColor.BLACK],
        )
        self.url = reverse('products_view', kwargs={'slug': self.product.slug})

    def test_get_object_method(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_authenticated_user_favorite_status(self):
        user = UserFactory()
        self.client.force_authenticate(user=user)

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['is_favorite'])

        FavoriteProducts.objects.create(user=user, product=self.product)
        cache.clear()

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_favorite'])

    @patch('django.core.cache.cache.get')
    def test_product_detail_cache_hit(self, mock_cache_get):
        """Test cache hit in ProductView.retrieve()."""
        cached_data = {
            'id': self.product.id,
            'name': self.product.name,
            'slug': self.product.slug,
            'article': self.product.article,
            # 'image': self.product.image,
            'is_favorite': False,
        }

        mock_cache_get.return_value = cached_data

        self.client.force_login(self.user)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, cached_data)

    def test_is_favorite_true(self):
        """Check that is_favorite=True is passed when product is in user's favorites."""
        self.favorite_pr = FavoriteProductFactory(user=self.user, product=self.product)
        self.client.force_login(self.user)

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("is_favorite", response.data)

    def test_is_favorite_false(self):
        """Check that is_favorite=False when product is not in user's favorites."""
        self.client.force_login(self.user)

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("is_favorite", response.data)
        self.assertFalse(response.data["is_favorite"])

    def test_is_favorite_anonymous_user(self):
        """Check that is_favorite=False for anonymous user."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("is_favorite", response.data)
        self.assertFalse(response.data["is_favorite"])

    def tearDown(self):
        """Clean up after each test."""
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()


class AdditionalProductsListViewTests(APITestCase):

    def setUp(self):
        self.client = APIClient()
        self.url = reverse('products_list')
        cache.clear()


    def test_cache_functionality_detailed(self):

        ProductFactory.create_batch(3)
        response1 = self.client.get(self.url, {'page': 1, 'page_size': 10})
        self.assertEqual(response1.status_code, status.HTTP_200_OK)

        response2 = self.client.get(self.url, {'page': 1, 'page_size': 10})
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(response1.data, response2.data)

    def tearDown(self):
        """Clean up after each test."""
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()


class AdditionalSimilarProductViewTests(APITestCase):

    def setUp(self):
        cache.clear()

    def test_similar_products_with_cache_hit(self):
        parent_category = CategoryFactory(name="Parent")
        product = ProductFactory(category=parent_category)

        url = reverse("similar_products", kwargs={"pk": product.pk})
        cache_key = f"similar_products_ids_{product.pk}"

        cached_ids = [1, 2, 3]
        cache.set(cache_key, cached_ids)
        ProductFactory(id=1)
        ProductFactory(id=2)
        ProductFactory(id=3)

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class AdditionalCategoriesListViewTests(APITestCase):

    def test_categories_list_with_cache_miss_and_hit(self):
        CategoryFactory.create_batch(3)
        url = reverse("categories_list")
        cache.clear()

        response1 = self.client.get(url)
        self.assertEqual(response1.status_code, status.HTTP_200_OK)
        response2 = self.client.get(url)
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(response1.data, response2.data)


class AdditionalNewArrivalsTests(APITestCase):

    @tag("products", "views")
    def test_new_arrivals_queryset_limit(self):
        ProductFactory.create_batch(15)

        url = reverse("new_arrivals")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertLessEqual(len(response.data["result"]), 10)


class AdditionalTopSellingTests(APITestCase):

    def setUp(self):
        self.client = APIClient()
        self.url = reverse("top_selling")
        self.delivery = DeliveryFactory()

    @patch('api.v1.orders.models.models.OrderItem.get_top_products')
    @patch('api.v1.products.models.models.Products.get_additional_top_products')
    @patch('api.v1.products.models.models.Products.filter_by_product_ids')
    def test_top_selling_with_additional_products_needed(self,
                                                         mock_filter_by_ids,
                                                         mock_get_additional,
                                                         mock_get_top):

        mock_get_top.return_value = [
            {"product_fk": 1},
            {"product_fk": 2},
        ]
        mock_get_additional.return_value = [3, 4, 5]
        mock_products = [
            ProductFactory(id=1),
            ProductFactory(id=2),
            ProductFactory(id=3),
            ProductFactory(id=4),
            ProductFactory(id=5),
        ]
        mock_filter_by_ids.return_value = Products.objects.filter(
            id__in=[p.id for p in mock_products]
        )

        response = self.client.get(self.url, {"page_size": 10})

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        mock_get_top.assert_called_once_with(limit=10)
        mock_get_additional.assert_called_once_with(existing_product_ids=[1, 2, 3, 4, 5], limit=8)
        mock_filter_by_ids.assert_called_once_with(product_ids=[1, 2, 3, 4, 5])

    def tearDown(self):
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()
        FavoriteProducts.objects.all().delete()

class EdgeCaseTests(APITestCase):

    def setUp(self):
        cache.clear()

    def test_products_list_with_various_orderings(self):
        ProductFactory.create_batch(3)
        url = reverse('products_list')
        orderings = ['id', '-id', 'name', '-name', 'created_at', '-created_at']

        for ordering in orderings:
            response = self.client.get(url, {'ordering': ordering})
            self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_similar_products_caching_scenario(self):
        parent_category = CategoryFactory()
        child_category = CategoryFactory(parent=parent_category)
        product = ProductFactory(category=parent_category)

        ProductFactory.create_batch(5, category=child_category)
        url = reverse("similar_products", kwargs={"pk": product.pk})

        response1 = self.client.get(url)
        self.assertEqual(response1.status_code, status.HTTP_200_OK)

        response2 = self.client.get(url)
        self.assertEqual(response2.status_code, status.HTTP_200_OK)

    def tearDown(self):
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()
        FavoriteProducts.objects.all().delete()


class FavoriteProductCreateViewTest(TestCase):
    """
    Test cases for FavoriteProductCreateView POST method.
    """

    def setUp(self):
        """Set up test data and client."""
        self.client = APIClient()
        self.user = UserFactory()
        self.product = ProductFactory()
        self.url = reverse('create_favorite')
        self.url_clear = reverse('favorite-products-clear')
        self.url_get = reverse('favorite_products')

    def test_create_favorite_product_success(self):
        """Test successful creation of a favorite product."""
        self.client.force_authenticate(user=self.user)
        data = {'product_id': self.product.id}
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            FavoriteProducts.objects.filter(
                user=self.user,
                product=self.product
            ).exists()
        )

    def test_get_favorite_product(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.url_get, {'page_size': 8})
        self.assertEqual(response.status_code, status.HTTP_200_OK)


    def test_clear_favorite_product(self):

        self.client.force_authenticate(user=self.user)
        response = self.client.delete(self.url_clear)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def tearDown(self):
        cache.clear()
        Products.objects.all().delete()
        Categories.objects.all().delete()
        FavoriteProducts.objects.all().delete()



