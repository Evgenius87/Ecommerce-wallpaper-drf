"""URL configuration for the PromoCode module in the ArtDealer project.

This module defines URL patterns for handling promo code operations such as 
applying a promo code to calculate discounted prices.

Available Endpoints:
    - /use-promocode/  (POST) - Apply a promo code to an order and get the discounted price.

Example Usage:
    Include this module in the root URL configuration:

    from django.urls import include, path

    urlpatterns = [
        path('api/v1/promocodes/', include('api.v1.promocodes.urls')),
    ]

    Request example:
        POST /api/v1/promocodes/use-promocode/
        {
            "promo_code": "DISCOUNT10",
            "price": 100.00
        }

    Response example:
        {
            "price_with_promo": 90.00
        }
"""
from django.urls import path

from api.v1.promocodes.views.promocode_views import PromoCodeView

urlpatterns = [
    path("use-promocode/", PromoCodeView.as_view(), name="use_promo_code"),
]
