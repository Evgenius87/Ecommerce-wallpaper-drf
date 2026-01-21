"""
URL configuration for the Examples app.

This module defines the URL patterns for the Examples app in API version 1.
It maps views to their respective endpoints.

Routes:
    - "": Maps to ExamplesListView and is accessible with the name "examples_list".
"""
from django.urls import path

from api.v1.examples.views.example_views import ExamplesListView

urlpatterns = [
    path("", ExamplesListView.as_view(), name="examples_list"),
]
