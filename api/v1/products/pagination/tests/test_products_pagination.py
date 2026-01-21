from django.urls import reverse
from django.test import tag
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory, APITestCase
from rest_framework import status

from api.v1.products.pagination.products_pagination import ProductPaginator
from api.v1.products.views.product_views import ProductsListView
from api.v1.products.factories.product_factories import ProductFactory


class ProductPaginationIntegrationTest(APITestCase):
    """
    Integration test for Product pagination logic. Tests include default and custom page sizes,
    specific page requests, and the maximum page size limit for the ProductPaginator.
    """

    def setUp(self):
        """
        Set up the test environment by creating an APIRequestFactory instance,
        initializing the view for Product listing, setting the URL, and creating
        a batch of Product instances.
        """
        self.factory = APIRequestFactory()
        self.view = ProductsListView.as_view()
        self.url = reverse("products_list")
        ProductFactory.create_batch(30)  # Create 30 products to test pagination

    @tag("products", "pagination")
    def test_pagination_default_page_size(self):
        """
        Test that the default pagination page size is applied when no page_size parameter
        is specified in the request.
        """
        request = self.factory.get(self.url)
        response = self.view(request)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), ProductPaginator.page_size)
        self.assertEqual(response.data["page"], 1)
        self.assertEqual(response.data["limit"], ProductPaginator.page_size)

    @tag("products", "pagination")
    def test_custom_page_size(self):
        """
        Test that a custom page size can be set through the page_size query parameter.
        """
        request = self.factory.get(self.url, {"page_size": 5})
        response = self.view(request)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 5)  # Expecting 5 items in the result
        self.assertEqual(response.data["page"], 1)
        self.assertEqual(response.data["limit"], 5)

    @tag("products", "pagination")
    def test_pagination_with_page_param(self):
        """
        Test that the page parameter is respected and that results start from the correct
        offset for page 2 with a page size of 3.
        """
        request = self.factory.get(self.url, {"page": 2, "page_size": 3})
        response = self.view(request)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 3)  # Expecting 3 items on page 2
        self.assertEqual(response.data["page"], 2)

    @tag("products", "pagination")
    def test_max_page_size_limit(self):
        """
        Test that the maximum page size limit is enforced. If a request specifies a page_size
        larger than the max allowed, the paginator should cap it at max_page_size.
        """
        request = self.factory.get(self.url, {"page_size": 30})
        response = self.view(request)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Ensure response is limited to max_page_size, even though 30 items exist
        self.assertEqual(len(response.data["result"]), ProductPaginator.max_page_size)
        self.assertEqual(response.data["limit"], ProductPaginator.max_page_size)

    @tag("products", "pagination")
    def test_get_limit_default(self):
        """
        Test the default limit behavior of ProductPaginator. If no limit parameter is provided,
        it should default to max_page_size.
        """
        paginator = ProductPaginator()
        request = self.factory.get(self.url)
        drf_request = Request(request)  # Wrap the Django request in a DRF Request
        limit = paginator.get_limit(drf_request)
        self.assertEqual(limit, paginator.max_page_size)

    @tag("products", "pagination")
    def test_get_limit_custom_value(self):
        """
        Test that the paginator respects a custom limit provided in the limit query parameter.
        """
        paginator = ProductPaginator()
        request = self.factory.get(self.url, {"limit": 5})
        drf_request = Request(request)  # Wrap the Django request in a DRF Request
        limit = paginator.get_limit(drf_request)
        self.assertEqual(limit, 5)
