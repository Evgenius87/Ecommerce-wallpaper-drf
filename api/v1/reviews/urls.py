from django.urls import path
from api.v1.reviews.views.reviews_views import (
    ReviewListView,
    ReviewCreateView,
    ReviewDeleteView,
    ReviewHelpfulAddView,
    )

urlpatterns = [
    path('', ReviewListView.as_view(), name='review-list'),
    path('create/', ReviewCreateView.as_view(), name='review-create'),
    path('delet/', ReviewDeleteView.as_view(), name='review-delet'),
    path('<int:pk>/helpful/', ReviewHelpfulAddView.as_view(), name='review-helpful'),
]
