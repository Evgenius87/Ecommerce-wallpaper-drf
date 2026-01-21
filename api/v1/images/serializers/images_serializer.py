from rest_framework import serializers

from api.v1.images.models import Images


class ImagesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Images
        fields = "__all__"
        extra_kwargs = {
            "name": {"validators": []},
        }

    def validate_size(self, value):
        if value <= 0:
            raise serializers.ValidationError("Size must be a positive number.")
        return value

