"""API routing and documentation setup for the ArtDealer project.

This module defines the URL routing for the ArtDealer API, including version v1

"""
from django.urls import include, path


urlpatterns = [
    path("v1/", include("api.v1.urls")),
]
