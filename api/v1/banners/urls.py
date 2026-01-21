from django.urls import path
from api.v1.banners.views.banners_views import BannerListView, BannerDetailView

urlpatterns = [
    path("", BannerListView.as_view(), name="banners"),
    path("banners/<int:pk>/", BannerDetailView.as_view(), name="banner-detail"),
]
