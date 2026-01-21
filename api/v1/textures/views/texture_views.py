from django.core.cache  import  cache
from rest_framework import generics, permissions
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, OpenApiResponse

from api.v1.textures.models.models import Textures
from api.v1.textures.serializers.texture_serializers import TextureSerializer, TexturePriceSerializer


@extend_schema(
    summary="Get all textures",
    description="Retrieve a list of all available textures.",
    responses={
        200: OpenApiResponse(
            response=TextureSerializer(many=True),
            description="A list of textures returned successfully."
        )
    },
)
class TextureListView(generics.ListAPIView):
    """
    View to list all textures.

    This view provides a list of all textures in the system, ordered by their
    ID. It is accessible to any user without authentication, as the permission 
    class `AllowAny` is used. Pagination is disabled for this view.

    Attributes:
        queryset (QuerySet): A queryset to retrieve all textures from the database.
        serializer_class (TextureSerializer): Serializer used to convert the texture 
                                              objects into JSON format.
        permission_classes (list): List of permissions that define who can access 
                                   this view (AllowAny in this case).
        pagination_class (None): Pagination is disabled for this view.
    """

    queryset = Textures.objects.all().order_by("id")
    serializer_class = TextureSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def list(self, request, *args, **kwargs):
        cache_key = "textures_list"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        response_data = serializer.data

        cache.set(cache_key, response_data, 60 * 15)
        return Response(response_data)

@extend_schema(
    summary="Get texture price by ID",
    description="Retrieve the price details of a specific texture using its ID.",
    parameters=[
        OpenApiParameter(
            name="id",
            description="ID of the texture",
            required=True,
            type=int,
            location=OpenApiParameter.PATH,
        ),
        OpenApiParameter(
            name="area",
            description="area of the texture",
            required=True,
            type=float,
            location=OpenApiParameter.QUERY,
        ),
        OpenApiParameter(
            name="is_premium",
            description="Is the texture premium",
            required=True,
            type=bool,
            location=OpenApiParameter.QUERY,
        ),
        OpenApiParameter(
            name="is_varnish",
            description="is the texture varnished",
            required=True,
            type=bool,
            location=OpenApiParameter.QUERY,
        ),
        OpenApiParameter(
            name="is_glue",
            description="is the texture with glue",
            required=True,
            type=bool,
            location=OpenApiParameter.QUERY,
        ),
    ],
    responses={
        200: OpenApiResponse(
            response=TexturePriceSerializer,
            description="Texture price details returned successfully."
        ),
        404: OpenApiResponse(description="Texture not found."),
    },
)
class TexturePriceView(generics.RetrieveAPIView):
    """
    View to retrieve the price of a specific texture.

    This view allows users to fetch the price information of a specific texture 
    identified by its ID. The permission class `AllowAny` ensures that any user 
    can access this view.

    Attributes:
        queryset (QuerySet): A queryset to retrieve all textures from the database.
        serializer_class (TexturePriceSerializer): Serializer used to convert the 
                                                  texture's price information into JSON.
        permission_classes (list): List of permissions that define who can access 
                                   this view (AllowAny in this case).
        lookup_field (str): The field used to identify the texture (in this case, `id`).
    """
    
    queryset = Textures.objects.all()
    serializer_class = TexturePriceSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "id"
