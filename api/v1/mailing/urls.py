"""
URL configuration for the Mailing app.

This module defines the URL patterns for the Mailing app in API version 1.
It includes the endpoint for managing email subscriptions.

Routes:
    - "subscription/": Maps to MailingView and is accessible with the name "send_email".
"""
from django.urls import path

from api.v1.mailing.views import MailingView

urlpatterns = [
    path("subscription/", MailingView.as_view(), name="send_email"),
]
