"""
URL configuration for the Interiors app.

This module defines the URL patterns for the Interiors app in API version 1.
It maps views to their respective endpoints.

Routes:
    - "": Maps to InteriorsListView and is accessible with the name "interiors_list".
"""
from django.urls import path

from api.v1.interiors.views.interiors_views import InteriorsListView

urlpatterns = [
    path("", InteriorsListView.as_view(), name="interiors_list"),
]
