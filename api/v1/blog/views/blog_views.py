from rest_framework import generics, permissions
from drf_spectacular.utils import extend_schema, OpenApiParameter
from api.v1.blog.models.models import Blog, Tag
from api.v1.blog.serializers.blog_serializers import BlogSerializer, TagSerializer


@extend_schema(
    summary="Retrieve a list of all tags",
    description="This API endpoint returns a list of all tags used in blogs.",
    responses={200: TagSerializer(many=True)}
)
class TagListView(generics.ListAPIView):
    """
    View for retrieving a list of all tags from the database. Returns a list
    of all tags used in blog posts.

    Attributes:
        queryset (QuerySet): Queryset that returns all tags.
        serializer_class (TagSerializer): Serializer to convert tag data.
        permission_classes (list): List of permissions required for accessing the endpoint.
    """
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None



@extend_schema(
    summary="Retrieve a list of all blog posts",
    description=(
        "This API endpoint returns a list of all published blog posts, "
        "ordered by creation date in descending order. "
        "You can filter posts by tag using the `tags` query parameter."
    ),
    parameters=[
        OpenApiParameter(
            name="tags",
            description="Filter posts by tag name (e.g., ?tags=tech).",
            required=False,
            type=str,
        ),
    ],
    responses={200: BlogSerializer(many=True)}
)
class BlogListView(generics.ListAPIView):
    """
    View for retrieving a list of all published blog posts. Posts are sorted
    by creation date in descending order. You can filter posts by tag using
    the `tags` query parameter.

    Attributes:
        serializer_class (BlogSerializer): Serializer to convert blog post data.
        permission_classes (list): List of permissions required for accessing the endpoint.
    """
    serializer_class = BlogSerializer
    permission_classes = [permissions.AllowAny]
    

    def get_queryset(self):
        queryset = Blog.objects.filter(is_published=True).order_by("-created_at")
        tags = self.request.query_params.get("tags")

        if tags:
            tag_list = tags.split(",")
            queryset = queryset.filter(tags__name__in=tag_list).distinct()

        return queryset


@extend_schema(
    summary="Retrieve a specific blog post",
    description="This API endpoint returns details of a specific blog post by its ID.",
    responses={200: BlogSerializer}
)
class BlogDetailView(generics.RetrieveAPIView):
    """
    View for retrieving a specific blog post by its ID.

    Attributes:
        queryset (QuerySet): Queryset that returns blog posts.
        serializer_class (BlogSerializer): Serializer to convert blog post data.
        permission_classes (list): List of permissions required for accessing the endpoint.
    """
    queryset = Blog.objects.filter(is_published=True)
    serializer_class = BlogSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "id"
