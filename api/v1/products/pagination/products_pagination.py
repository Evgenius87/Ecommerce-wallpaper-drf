"""Custom pagination for the Products module in the ArtDealer project.

This module defines a custom paginator for product listings, allowing control over 
page size, limits, and response format.

Classes:
    - ProductPaginator: A pagination class with custom response structure.

Attributes:
    - page_size (int): Default number of items per page.
    - page_size_query_param (str): Query parameter for specifying page size.
    - max_page_size (int): Maximum number of items allowed per page.

Methods:
    - get_limit(request): Retrieves the pagination limit from query parameters.
    - get_paginated_response(data): Returns a custom paginated response format.

Example Usage:
    In a Django REST framework view:

    class ProductListView(generics.ListAPIView):
        queryset = Products.objects.all()
        serializer_class = ProductSerializer
        pagination_class = ProductPaginator

    Request example:
        GET /api/v1/products/?page=2&page_size=5

    Response example:
        {
            "page": 2,
            "limit": 5,
            "total": 50,
            "links": {
                "next": "http://api.example.com/products/?page=3",
                "previous": "http://api.example.com/products/?page=1"
            },
            "result": [...]
        }
"""
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class ProductPaginator(PageNumberPagination):
    """
    Custom paginator for paginating product listings with flexible page size control.
    """

    page_size = 1
    page_size_query_param = "page_size"
    max_page_size = 25

    def get_limit(self, request):
        """Get pagination limit from request query parameters.

        Args:
            request (Request): The incoming HTTP request.

        Returns:
            int: The pagination limit specified in the query parameters, 
            defaults to max_page_size if not provided.
        """
        return int(request.query_params.get("limit", self.max_page_size))

    def get_paginated_response(self, data):
        """Generate a paginated response with additional metadata.

        Args:
            data (list): The list of serialized data to be paginated.

        Returns:
            Response: A DRF response containing paginated data with additional pagination details.
        """
        return Response(
            {
                "page": self.page.number,
                "limit": self.page.paginator.per_page,
                "total": self.page.paginator.count,
                "links": {
                    "next": self.get_next_link(),
                    "previous": self.get_previous_link(),
                },
                "result": data,
            }
        )
