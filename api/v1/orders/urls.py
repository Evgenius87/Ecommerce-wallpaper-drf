"""URL configuration for the order-related API endpoints in the ArtDealer project.

This module defines URL patterns for managing orders, including quick order creation, 
standard order processing, order retrieval, order listing, and PDF generation.

Views:
    - QuickOrderView: Handles quick order creation without additional details.
    - OrderView: Handles standard order creation with delivery and additional details.
    - OrderCheckView: Retrieves a specific order based on its ID.
    - OrdersView: Lists all orders for the authenticated user.
    - CreatePDFView: Generates and serves a PDF version of an order.

Attributes:
    urlpatterns (list): List of URL patterns for order-related operations.

Example:
    - Quick order creation:
        POST http://localhost:8000/api/v1/orders/quickorder/
    
    - Standard order creation:
        POST http://localhost:8000/api/v1/orders/order/

    - Retrieve a specific order (authenticated users only):
        GET http://localhost:8000/api/v1/orders/1/

    - List all orders (authenticated users only):
        GET http://localhost:8000/api/v1/orders/

    - Generate and download an order PDF:
        GET http://localhost:8000/api/v1/orders/create-pdf/1/
"""
from django.urls import path

from api.v1.orders.views.order_views import (
    OrdersView,
    OrderView,
    QuickOrderView,
    OrderCheckView,
    CreatePDFView,
)

urlpatterns = [
    path("quickorder/", QuickOrderView.as_view(), name="quick_order"),
    path("order/", OrderView.as_view(), name="order"),
    path("<int:id>/", OrderCheckView.as_view(), name="check_order"),
    path("", OrdersView.as_view(), name="orders"),
    path("create-pdf/<int:order_id>/", CreatePDFView.as_view(), name="create_pdf"),
]
