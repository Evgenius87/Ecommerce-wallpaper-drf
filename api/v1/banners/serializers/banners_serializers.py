from rest_framework import serializers
from api.v1.banners.models.models import Banners
from api.v1.images.serializers import ImagesSerializer


class BannerSerializer(serializers.ModelSerializer):
    image = ImagesSerializer(read_only=True)
    
    class Meta:
        model = Banners
        fields = [
            "id",
            "title",
            "subtitle",
            "image",
            "link",
            "is_active"
        ]
