from rest_framework import generics, permissions
from api.v1.banners.models.models import Banners
from api.v1.banners.serializers.banners_serializers import BannerSerializer


class BannerListView(generics.ListAPIView):
    """
    API view for listing all active banners.
    """

    queryset = Banners.objects.filter(is_active=True) 
    serializer_class = BannerSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None 


class BannerDetailView(generics.RetrieveAPIView):
    """
    API view for retrieving a single banner by ID.
    """

    queryset = Banners.objects.all()
    serializer_class = BannerSerializer
    permission_classes = [permissions.AllowAny]

