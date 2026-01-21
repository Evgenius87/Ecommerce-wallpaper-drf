"""Views for managing products in the ArtDealer project.

This module provides API views for retrieving and managing products, categories,
favorite products, and product listings. It includes support for paginated listings,
filtering, and managing user-specific favorite products.

Views:
    - ProductView: Retrieve a single product by slug.
    - ProductsListView: List all products with pagination.
    - SimilarProductView: List similar products based on category.
    - ColorList: Retrieve a list of product color choices.
    - FavoriteProductView: List user's favorite products.
    - FavoriteProductCreateView: Add a product to favorites.
    - FavoriteProductViewDestroy: Remove a product from favorites.
    - CategoriesListView: List root-level product categories.
    - NewArrivalsView: List the most recently added products.
    - TopSellingProductsView: List top-selling products.

Example Usage:
    - Retrieve a product by slug:
        GET /api/v1/products/{slug}/

    - Get a list of products:
        GET /api/v1/products/

    - Add a product to favorites:
        POST /api/v1/products/favorites/
"""
import random

from django.db.models import Q
from django.http import Http404
from django.core.cache import cache
from django.contrib.postgres.search import SearchVector
from drf_spectacular.utils import (
    extend_schema,
    OpenApiParameter,
    OpenApiTypes,
    extend_schema_view,
    OpenApiExample,
    OpenApiResponse,
)
from rest_framework import generics, permissions, status
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from api.v1.orders.models.models import OrderItem
from api.v1.products.models.models import Categories, FavoriteProducts, Products
from api.v1.products.pagination.products_pagination import ProductPaginator
from api.v1.products.serializers.product_serializers import (
    CategorySerializer,
    FavoriteProductSerializer,
    ProductCategorySerializer,
    ProductSerializer,
)


@extend_schema(
    summary="Get product by slug",
    description="This endpoint allows you to get product details by its slug. Public access.",
    parameters=[
        OpenApiParameter(
            name="slug",
            description="Unique product identifier (slug)",
            required=True,
            type=str,
            location=OpenApiParameter.PATH,
        )
    ],
    responses={
        200: OpenApiResponse(
            response=ProductSerializer,
            description="Successful response with product details.",
        ),
        404: OpenApiResponse(
            description="Product not found.",
        ),
    },
)
class ProductView(generics.RetrieveAPIView):
    """Retrieve a single product based on its slug.

    Allows public access to retrieve product details. Additionally, checks
    if the authenticated user has marked the product as a favorite.

    Attributes:
        queryset (QuerySet): Retrieves all product instances.
        serializer_class (Serializer): ProductSerializer for response formatting.
        permission_classes (list): AllowAny permission to access publicly.
        lookup_field (str): Field used to retrieve a product by slug.
    """
    queryset = Products.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def retrieve(self, request, *args, **kwargs):
        """
        Retrieve a single product with caching of serialized data.
        """
        slug = self.kwargs.get(self.lookup_field)
        user_id = request.user.id if request.user.is_authenticated else 'anonymous'
        cache_key = f"product_detail_{slug}_{user_id}"

        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)

        instance = self.get_object()
        serializer = self.get_serializer(instance)
        serialized_data = serializer.data

        cache.set(cache_key, serialized_data, 60 * 60 * 24)
        return Response(serialized_data)

    def get_object(self):
        """
        Retrieve a single product instance without caching.
        """
        return super().get_object()

    def get_serializer_context(self):
        """Add extra context to the serializer, checking if the product is a favorite.

        Returns:
            dict: Serializer context with 'is_favorite' flag.
        """
        context = super().get_serializer_context()
        user = self.request.user

        if user.is_authenticated:
            is_favorite = FavoriteProducts.objects.filter(
                user=user, product=self.get_object()
            ).exists()
        else:
            is_favorite = False

        context["is_favorite"] = is_favorite
        return context


    def get_serializer_context(self):
        """Add extra context to the serializer, checking if the product is a favorite.

        Returns:
            dict: Serializer context with 'is_favorite' flag.
        """
        context = super().get_serializer_context()
        user = self.request.user

        if user.is_authenticated:
            is_favorite = FavoriteProducts.objects.filter(
                user=user, product=self.get_object()
            ).exists()
        else:
            is_favorite = False

        context["is_favorite"] = is_favorite
        return context


@extend_schema(
    summary="Get a list of products",
    description="This endpoint retrieves a paginated list of products. Public access.",
    parameters=[
        OpenApiParameter(
            name="page",
            description="Page number for pagination.",
            required=False,
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
        ),
        OpenApiParameter(
            name="page_size",
            description="Number of results to return per page.",
            required=False,
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
        ),
        OpenApiParameter(
            name="search",
            description="search by the first letters of the name",
            required=False,
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
        ),
        OpenApiParameter(
            name="colors",
            description="search by the color hex",
            required=False,
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
        ),
        OpenApiParameter(
            name="category",
            description="search by category",
            required=False,
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
        ),
    ],
    responses={
        200: OpenApiResponse(
            response=ProductSerializer(many=True),
            description="Successful response with a paginated list of products.",
        ),
    },
)
class ProductsListView(generics.ListAPIView):
    """List all products with pagination support.

    Attributes:
        queryset (QuerySet): Retrieves all product instances.
        serializer_class (Serializer): ProductSerializer for response formatting.
        pagination_class (Paginator): ProductPaginator for pagination control.
        permission_classes (list): AllowAny permission to access publicly.
    """

    serializer_class = ProductSerializer
    pagination_class = ProductPaginator
    permission_classes = [permissions.AllowAny]
    ordering = ["id"]

    def list(self, request, *args, **kwargs):
        page = request.query_params.get('page', '1')
        page_size = request.query_params.get('page_size', '20')

        ordering = request.query_params.get('ordering', 'id')
        search = request.query_params.get('search', '')
        category = request.query_params.get('category', '')
        colors = self.request.query_params.get('colors', '').strip()

        cache_key = f"products_list_page_{page}_size_{page_size}_order_{ordering}_search_{search}_cat_{category}_color_{colors}"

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
        Get queryset with optional search and category filtering.

        Returns:
            QuerySet: Filtered and ordered product queryset.
        """
        queryset = Products.objects.select_related('category', 'image').all()
        search = self.request.query_params.get('search', '').strip()
        category = self.request.query_params.get('category', '').strip()
        colors = self.request.query_params.get('colors', '').strip()
        ordering = self.request.query_params.get('ordering', 'id')

        if search:
            search_query = Q(
                name__icontains=search
            ) | Q(
                article__icontains=search
            )
            queryset = queryset.filter(search_query)

        if category:
            try:
                category_id = int(category)
                category_obj = Categories.objects.get(pk=category_id)
                category_and_descendants = category_obj.get_descendants(include_self=True)
                queryset = queryset.filter(category__in=category_and_descendants)
            except (ValueError, Categories.DoesNotExist):
                queryset = queryset.none()

        if colors:
            color_list = [c.strip() for c in colors.split(',')]
            if color_list:
                color_query = Q()
                for color in color_list:
                    color_query |= Q(colors__contains=color)
                queryset = queryset.filter(color_query)

        if ordering in ['id', '-id', 'name', '-name', 'created_at', '-created_at']:
            queryset = queryset.order_by(ordering)
        else:
            queryset = queryset.order_by('id')

        return queryset


@extend_schema(
    summary="Retrieve Similar Products",
    description="Retrieve a list of similar products based on the category of a given product.",
    responses={
        200: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Paginated response with similar products",
            examples=[
                OpenApiExample(
                    name="Success Response",
                    value={
                        "page": 1,
                        "limit": 1,
                        "total": 0,
                        "links": {
                            "next": None,
                            "previous": None
                        },
                        "result": [
                            {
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
                            }
                        ]
                    },
                    response_only=True
                )
            ]
        ),
        404: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Product not found",
            examples=[
                OpenApiExample(
                    name="Not Found Response",
                    value={"detail": "Product not found"},
                    response_only=True
                )
            ]
        ),
    },
)
class SimilarProductView(generics.ListAPIView):
    """
    API view for retrieving a list of similar products based on the category of a given product.

    Attributes:
        serializer_class (ProductSerializer): Serializer class for the product.
        permission_classes (list): Permissions required to access the view.
        SIMILAR_PRODUCT_LIMIT (int): The maximum number of similar products to retrieve.

    Methods:
        get_queryset(): Retrieves the queryset of similar products.
    """

    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "pk"
    SIMILAR_PRODUCT_LIMIT = 10

    def get_queryset(self):
        """
        Retrieves the queryset of similar products based on the category of the given product.

        Returns:
            QuerySet: A queryset of similar products, or an empty queryset if the product has no category.
        """
        product_id = self.kwargs.get(self.lookup_field)
        cache_key = f"similar_products_ids_{product_id}"

        cached_product_ids = cache.get(cache_key)
        if cached_product_ids is not None:
            return Products.objects.filter(id__in=cached_product_ids).select_related("category", "image")

        product = get_object_or_404(
            Products.objects.select_related("category"),
            pk=product_id,
        )

        if product.category:
            category_and_descendants = product.category.get_descendants(include_self=True)
            all_product_ids = list(Products.objects.filter(
                category__in=category_and_descendants
            ).exclude(
                pk=product_id
            ).values_list('id', flat=True))

            if len(all_product_ids) <= self.SIMILAR_PRODUCT_LIMIT:
                random_product_ids = all_product_ids
            else:
                random_product_ids = random.sample(all_product_ids, self.SIMILAR_PRODUCT_LIMIT)

            products = Products.objects.filter(
                id__in=random_product_ids
            ).select_related("category", "image")
            product_ids = random_product_ids
            cache.set(cache_key, product_ids, 60 * 60)

            return products
        else:
            return Products.objects.none()


@extend_schema(
    summary="Get Product Colors",
    responses={
        200: {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "hex": {"type": "string", "example": "#000000"},
                    "name": {"type": "string", "example": "Black"}
                }
            }
        }
    },
    examples=[
        OpenApiExample(
            name="Colors Example",
            description="Example response for the list of available colors.",
            value=[
                {"hex": "#000000", "name": "Black"},
                {"hex": "#808080", "name": "Gray"},
                {"hex": "#FFFFFF", "name": "White"},
                {"hex": "#FF0000", "name": "Red"},
                {"hex": "#FFA500", "name": "Orange"},
                {"hex": "#FFFF00", "name": "Yellow"},
                {"hex": "#471818", "name": "Brown"},
                {"hex": "#008000", "name": "Green"},
                {"hex": "#0000FF", "name": "Blue"},
                {"hex": "#ADD8E6", "name": "Light blue"},
                {"hex": "#800080", "name": "Purple"},
                {"hex": "#FFC0CB", "name": "Pink"}
            ],
            response_only=True
        )
    ]
)
class ColorList(generics.ListAPIView):
    """
    API view for retrieving a list of available product colors.

    Attributes:
        permission_classes (list): Permissions required to access the view.

    Methods:
        get_queryset(): Returns an empty queryset.
        list(request, *args, **kwargs): Returns a list of colors with their hex values and names.
    """

    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_queryset(self):
        """
        Returns an empty queryset, as this view does not require a database query.

        Returns:
            QuerySet: An empty queryset.
        """
        return Products.objects.none()

    def list(self, request, *args, **kwargs):
        """
        Returns a list of colors available for products.

        Args:
            request (Request): The request object.

        Returns:
            Response: A response containing the list of colors.
        """
        colors = [
            {"hex": color[0], "name": color[1]}
            for color in Products.ProductsColor.choices
        ]
        return Response(colors)


@extend_schema(
    summary="Get Favorite Products",
    responses={
        200: OpenApiResponse(
            response=OpenApiResponse(
            response=FavoriteProductSerializer(many=True),
            description="Список улюблених товарів з ID улюблених записів.",
            ),)
    },
)
class FavoriteProductView(generics.ListAPIView):
    """
    API view to retrieve and add favorite products for the authenticated user.

    Attributes:
        serializer_class (FavoriteProductSerializer): Serializer class for favorite products.
        permission_classes (list): Permissions required to access the view.
        ordering (list): Default ordering of the queryset.

    Methods:
        get_queryset(): Retrieves the favorite products for the authenticated user.
    """

    serializer_class = FavoriteProductSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        Retrieves the queryset of favorite products for the current user.

        Returns:
            QuerySet: A queryset of the user's favorite products.
        """
        return FavoriteProducts.objects.filter(user=self.request.user).select_related('product')

@extend_schema_view(
    post=extend_schema(
        summary="Create Favorite Product",
        request=FavoriteProductSerializer,
        responses={
            201: {
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "example": 1},
                    "product": {"type": "integer", "example": 10}
                }
            }
        },
        examples=[
            OpenApiExample(
                name="Favorite Product Create Example",
                description="Example request for adding a product to favorites.",
                value={"product_id": 1},
                request_only=True
            ),
            OpenApiExample(
                name="Favorite Product Create Response Example",
                description="Example response for adding a product to favorites.",
                value={"id": 1, "product": 11},
                response_only=True
            )
        ]
    )
)
class FavoriteProductCreateView(generics.CreateAPIView):
    """
    API view to add a product to the authenticated user's favorites.

    Attributes:
        serializer_class (FavoriteProductSerializer): Serializer class for favorite products.
        permission_classes (list): Permissions required to access the view.

    Methods:
        post(request, *args, **kwargs): Handles the creation of a favorite product entry.
    """

    serializer_class = FavoriteProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """
        Handles the creation of a new favorite product for the authenticated user.

        Args:
            request (Request): The request object containing product data.

        Returns:
            Response: A response containing the serialized favorite product data.
        """
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data.get("product", None)
        FavoriteProducts.objects.create(
            user=request.user, product=product
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Destroy Product from Favorite",
    request=None,
    responses={204: None},
    examples=[
        OpenApiExample(
            name="Favorite Product Delete Example",
            description="Example request for deleting a product from favorites.",
            value=None,
            response_only=True
        )
    ]
)
class FavoriteProductViewDestroy(generics.DestroyAPIView):
    """
    API view to remove a product from the authenticated user's favorites by product ID.

    URL pattern: /favorites/product/<int:product_id>/

    Attributes:
        serializer_class (FavoriteProductSerializer): Serializer class for favorite products.
        permission_classes (list): Permissions required to access the view.
        lookup_field (str): Field used for lookup (product_id instead of pk).
    """

    serializer_class = FavoriteProductSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'product_id'

    def get_queryset(self):
        """
        Retrieves the queryset of favorite products for the current user.

        Returns:
            QuerySet: A queryset of the user's favorite products.
        """
        return FavoriteProducts.objects.filter(user=self.request.user)

    def get_object(self):
        """
        Retrieves the favorite product object by product ID.

        Returns:
            FavoriteProducts: The favorite product instance to be deleted.

        Raises:
            Http404: If the favorite product is not found.
        """
        product_id = self.kwargs.get('product_id')
        try:
            return self.get_queryset().get(product_id=product_id)
        except FavoriteProducts.DoesNotExist:
            raise Http404("Favorite product not found")

@extend_schema(
    summary="Clear All Favorite Products",
    responses={
        204: OpenApiResponse(
            description="All favorites successfully deleted"
        )
    }
)
class FavoriteProductsClearView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, *args, **kwargs):
        FavoriteProducts.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@extend_schema(
    summary="Get Categories with Children",
    description="Retrieve the list of root categories.",
    responses={
        200: {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "example": 1},
                    "name": {"type": "string", "example": "Electronics"},
                    "slug": {"type": "string", "example": "electronics"},
                }
            }
        }
    },
    examples=[
        OpenApiExample(
            name="Categories Example",
            description="Example response for category list.",
            value=[
                {"id": 1, "name": "summer", "children": [
                    {"id": 2, "name": "beach", "children": []},
                ]},
                {"id": 2, "name": "winter", "children": []}
            ],
            response_only=True
        )
    ]
)
class CategoriesListView(generics.ListAPIView):
    """
    API view to retrieve the list of root categories.

    Attributes:
        queryset (QuerySet): Root categories of the product catalog.
        serializer_class (CategorySerializer): Serializer class for categories.
        permission_classes (list): Permissions required to access the view.
        pagination_class (None): Disables pagination.
    """
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_queryset(self):
        return Categories.objects.root_nodes().select_related("parent")

    def list(self, request, *args, **kwargs):
        cache_key = "root_categories_serialized"

        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)

        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        serialized_data = serializer.data

        cache.set(cache_key, serialized_data, 60 * 60)
        return Response(serialized_data)


@extend_schema(
    summary="Retrieve the Latest Products",
    description="Retrieve a list of Latest Products ",
    responses={
        200: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Paginated response with similar products",
            examples=[
                OpenApiExample(
                    name="Success Response",
                    value={
                            "page": 1,
                            "limit": 1,
                            "total": 6,
                            "links": {
                                "next": "http://127.0.0.1:8000/api/v1/products/new-arrivals/?page=2",
                                "previous": None
                            },
                            "result": [
                                {
                                    "id": 6,
                                    "name": "Product_6",
                                    "slug": "product_6",
                                    "article": "P6D6",
                                    "image": {
                            "id": 1,
                            "name": "my_photo",
                            "type": "png",
                            "url": "https://fyiuoxfid.supabase.co/storage/v1/object/public/ArtPet_bucket/90197332.png?",
                            "size": 776026,
                            "uploaded_at": "2025-04-01T13:26:07.537957+03:00",
                            "updated_at": "2025-04-01T13:26:07.537957+03:00"
                          },
                                    "is_favorite": False,
                                    "colors": [
                                        "#808080",
                                        "#471818",
                                        "#0000FF"
                                    ]
                                }
                            ]
                    },
                    response_only=True
                )
            ]
        ),
        404: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Product not found",
            examples=[
                OpenApiExample(
                    name="Not Found Response",
                    value={"detail": "Product not found"},
                    response_only=True
                )
            ]
        ),
    },
)
class NewArrivalsView(generics.ListAPIView):
    """
    API view to retrieve the latest products added to the catalog.

    Attributes:
        NEW_PRODUCTS_LIMIT (int): The maximum number of new products to retrieve.
        queryset (QuerySet): New products ordered by creation date.
        serializer_class (ProductSerializer): Serializer class for products.
        permission_classes (list): Permissions required to access the view.
    """

    NEW_PRODUCTS_LIMIT = 10

    queryset = Products.objects.order_by("-created_at")[:NEW_PRODUCTS_LIMIT]
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]


@extend_schema(
    summary="Top Selling Products",
    description="Return list of top selling products",
    responses={
        200: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Paginated response with top selling products",
            examples=[
                OpenApiExample(
                    name="Success Response",
                    value={
                            "page": 1,
                            "limit": 1,
                            "total": 6,
                            "links": {
                                "next": "http://127.0.0.1:8000/api/v1/products/new-arrivals/?page=2",
                                "previous": None
                            },
                            "result": [
                                {
                                    "id": 6,
                                    "name": "Product_6",
                                    "slug": "product_6",
                                    "article": "P6D6",
                                    "image": {
                            "id": 1,
                            "name": "my_photo",
                            "type": "png",
                            "url": "https://fyiuoxfid.supabase.co/storage/v1/object/public/ArtPet_bucket/90197332.png?",
                            "size": 776026,
                            "uploaded_at": "2025-04-01T13:26:07.537957+03:00",
                            "updated_at": "2025-04-01T13:26:07.537957+03:00"
                          },
                                    "is_favorite": False,
                                    "colors": [
                                        "#808080",
                                        "#471818",
                                        "#0000FF"
                                    ]
                                }
                            ]
                    },
                    response_only=True
                )
            ]
        ),
        404: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Product not found",
            examples=[
                OpenApiExample(
                    name="Not Found Response",
                    value={"detail": "Product not found"},
                    response_only=True
                )
            ]
        ),
    },
)
class TopSellingProductsView(generics.ListAPIView):
    """
    API view to retrieve the top-selling products.

    Attributes:
        TOP_PRODUCTS_LIMIT (int): The maximum number of top-selling products to retrieve.
        serializer_class (ProductSerializer): Serializer class for products.
        permission_classes (list): Permissions required to access the view.

    Methods:
        get_queryset(): Retrieves the top-selling products based on sales data.
    """

    TOP_PRODUCTS_LIMIT = 10

    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """
        Retrieves the top-selling products based on order data.

        Returns:
            QuerySet: A queryset of top-selling products.
        """
        top_products = OrderItem.get_top_products(limit=self.TOP_PRODUCTS_LIMIT)
        product_ids = [item["product_fk"] for item in top_products]

        if len(product_ids) < self.TOP_PRODUCTS_LIMIT:
            additional_needed = self.TOP_PRODUCTS_LIMIT - len(product_ids)
            additional_product_ids = Products.get_additional_top_products(
                existing_product_ids=product_ids, limit=additional_needed
            )
            product_ids += additional_product_ids

        return Products.filter_by_product_ids(product_ids=product_ids)
