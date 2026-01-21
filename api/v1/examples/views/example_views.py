from drf_spectacular.utils import extend_schema
from django.core.cache import cache
from rest_framework import generics
from rest_framework import permissions
from rest_framework.response import Response

from api.v1.examples.models.models import Examples
from api.v1.examples.serializers.example_serializers import ExampleSerializer
from api.v1.products.pagination.products_pagination import ProductPaginator


@extend_schema(
    summary="List all Examples",
    description="Returns a list of all Example objects.",
    responses={
        200: ExampleSerializer(many=True),
    },
)
class ExamplesListView(generics.ListAPIView):
    """
    API view for listing all Example objects.

    This view handles GET requests to retrieve a list of all Examples from the database.
    - Allows public access (no authentication required).
    - No pagination is applied, all records are returned in one response.
    - Objects are ordered by 'id'.

    Attributes:
        queryset (QuerySet): All Interiors objects in the database.
        serializer_class (Serializer): The serializer class used to format the response data.
        permission_classes (list): Specifies that any user can access the view.
        pagination_class (ProductPaginator): Implement pagination.
        ordering (list): Orders results by 'id'.
    """

    pagination_class = ProductPaginator
    serializer_class = (
        ExampleSerializer  # Specifies the serializer to use for formatting the output
    )
    permission_classes = [
        permissions.AllowAny
    ]  # Allows any user to access this view (no authentication needed)
    ordering = ["id"]  # Orders results by ID by default

    def list(self, request, *args, **kwargs):
        """
        List examples with caching support.

        Caches the response for 15 minutes based on pagination parameters.

        Args:
            request: The HTTP request object.

        Returns:
            Response: Cached or fresh response with examples data.
        """
        page = request.query_params.get('page', '1')
        page_size = request.query_params.get('page_size', '20')

        cache_key = f"examples_list_page_{page}_size_{page_size}"

        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)

        queryset = self.get_queryset()
        page_obj = self.paginate_queryset(queryset)

        if page_obj is not None:
            serializer = self.get_serializer(page_obj, many=True)
            paginated_response = self.get_paginated_response(serializer.data)
            cache.set(cache_key, paginated_response.data, 60 * 15)
            return paginated_response

        serializer = self.get_serializer(queryset, many=True)
        response_data = serializer.data
        cache.set(cache_key, response_data, 60 * 15)
        return Response(response_data)

    def get_queryset(self):
        """
        Get the queryset for Examples.

        Returns:
            QuerySet: All Examples objects ordered by id.
        """
        return Examples.objects.all().order_by('id')
