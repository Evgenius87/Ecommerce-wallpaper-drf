"""URL configuration for the Textures module in the ArtDealer project.

This module defines URL patterns for handling texture-related operations such as 
listing available textures and retrieving the price of a specific texture.

Available Endpoints:
    - /textures/               (GET) - Retrieve a list of all textures.
    - /textures/texture-price/<id>/  (GET) - Retrieve the price of a specific texture by its ID.

Example Usage:
    Include this module in the root URL configuration:

    from django.urls import include, path

    urlpatterns = [
        path('api/v1/textures/', include('api.v1.textures.urls')),
    ]

    Request example for listing textures:
        GET /api/v1/textures/

    Response example for listing textures:
        [
            {
                "id": 1,
                "name": "Wooden Texture",
                "price": 25.00
            },
            {
                "id": 2,
                "name": "Marble Texture",
                "price": 40.00
            }
        ]

    Request example for texture price:
        GET /api/v1/textures/texture-price/1/

    Response example for texture price:
        {
            "id": 1,
            "name": "Wooden Texture",
            "price": 25.00
        }
"""
from django.urls import path

from api.v1.textures.views.texture_views import TextureListView, TexturePriceView

urlpatterns = [
    path("", TextureListView.as_view(), name="textures_list"),
    path("texture-price/<int:id>/", TexturePriceView.as_view(), name="texture_price"),
]
