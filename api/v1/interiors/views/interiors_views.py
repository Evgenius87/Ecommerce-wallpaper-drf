from django.core.cache import cache
from rest_framework import generics
from rest_framework import permissions
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from api.v1.interiors.models.models import Interiors
from api.v1.interiors.serializers.interiors_serializers import InteriorSerializer




@extend_schema(
    summary="Retrieve a list of all interiors",
    description="This API endpoint returns a list of all available interiors with their details such as ID, name, and image.",
    responses={200: InteriorSerializer(many=True)}
)
class InteriorsListView(generics.ListAPIView):
    """
    API view for listing all Interior objects.

    This view handles GET requests to retrieve a list of all Interiors from the database.
    - Allows public access (no authentication required).
    - Objects are ordered by 'id'.

    Attributes:
        queryset (QuerySet): All Interiors objects in the database.
        serializer_class (Serializer): The serializer class used to format the response data.
        permission_classes (list): Specifies that any user can access the view.
        ordering (list): Orders results by 'id'.
    """

    serializer_class = (
        InteriorSerializer  # Specifies the serializer to use for formatting the output
    )
    pagination_class = None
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

        cache_key = f"interiors_list_page_{page}_size_{page_size}"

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
        return Interiors.objects.all().order_by('id')
