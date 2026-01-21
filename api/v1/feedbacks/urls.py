"""URL configuration for the feedback API in the ArtDealer project.

This module defines the routing for the feedback-related API endpoints, allowing users 
to submit feedback through the `FeedbackView`. The view handles feedback creation and 
provides appropriate responses.

Attributes:
    urlpatterns (list): A list of URL patterns for feedback-related operations.

Example:
    To submit feedback, send a `POST` request to the following endpoint:
        http://localhost:8000/api/v1/feedbacks/
"""
from django.urls import path

from api.v1.feedbacks.views.feedback_views import FeedbackView

urlpatterns = [
    path("", FeedbackView.as_view(), name="create_feedbacks"),
]
