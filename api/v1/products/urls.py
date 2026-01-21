"""URL configuration for the Products module in the ArtDealer project.

This module defines URL patterns for handling product-related API endpoints, including 
product listings, favorite products, categories, and new arrivals.

Available Endpoints:
    - /favorite/                  (GET)    - List favorite products for authenticated users.
    - /favorite/create/           (POST)   - Add a product to the user's favorites.
    - /favorite/<int:pk>/          (DELETE) - Remove a product from the user's favorites.
    - /top-selling/                (GET)    - Get a list of top-selling products.
    - /new-arrivals/               (GET)    - Get a list of newly added products.
    - /similar-products/<int:pk>/   (GET)    - Get a list of similar products.
    - /products-colors/             (GET)    - Retrieve available product colors.
    - /categories/                  (GET)    - List all product categories.
    - /<slug:slug>/                  (GET)    - Retrieve a single product by slug.
    - /                              (GET)    - List all available products.

Example Usage:
    Include this module in the root URL configuration:

    from django.urls import include, path

    urlpatterns = [
        path('api/v1/products/', include('api.v1.products.urls')),
    ]
"""
from django.urls import path

from api.v1.products.views.product_views import (
    CategoriesListView,
    ColorList,
    FavoriteProductView,
    FavoriteProductViewDestroy,
    NewArrivalsView,
    ProductsListView,
    ProductView,
    SimilarProductView,
    TopSellingProductsView,
    FavoriteProductCreateView,
    FavoriteProductsClearView,
)


urlpatterns = [
        path("favorite/", FavoriteProductView.as_view(), name="favorite_products"),
    path("favorite/create/", FavoriteProductCreateView.as_view(), name="create_favorite"),
    path("favorites/<int:product_id>/", FavoriteProductViewDestroy.as_view(),
        name="favorite_products_detail",
    ),
    path("favorites/clear/", FavoriteProductsClearView.as_view(), name="favorite-products-clear"),
    path("top-selling/", TopSellingProductsView.as_view(), name="top_selling"),
    path("new-arrivals/", NewArrivalsView.as_view(), name="new_arrivals"),
    path(
        "similar-products/<int:pk>/",
        SimilarProductView.as_view(),
        name="similar_products",
    ),
    path("products-colors/", ColorList.as_view(), name="colors_list"),
    path("categories/", CategoriesListView.as_view(), name="categories_list"),
    path("<slug:slug>/", ProductView.as_view(), name="products_view"),
    path("", ProductsListView.as_view(), name="products_list"),
]