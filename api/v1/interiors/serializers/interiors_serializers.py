from rest_framework import serializers
from drf_spectacular.utils import extend_schema_serializer, OpenApiExample

from api.v1.interiors.models.models import Interiors
from api.v1.images.serializers.images_serializer import ImagesSerializer

@extend_schema_serializer(
    examples=[
        OpenApiExample(
            name="Interior example",
            description="Example of an interior object including name and image URL.",
            value={
                "id": 1,
                "name": "Modern Interior",
                "image": {
                            "id": 1,
                            "name": "my_photo",
                            "type": "png",
                            "url": "https://fyiuoxfid.supabase.co/storage/v1/object/public/ArtPet_bucket/90197332.png?",
                            "size": 776026,
                            "uploaded_at": "2025-04-01T13:26:07.537957+03:00",
                            "updated_at": "2025-04-01T13:26:07.537957+03:00"
                          },
            },
            response_only=True,
        )
    ]
)

class InteriorSerializer(serializers.ModelSerializer):
    """
    Serializer for the Interiors model.

    This serializer is responsible for converting Interiors model instances
    to and from JSON format in API responses.

    Meta attributes:
        model (DjangoModel): References the Interiors model.
        fields (list): Specifies the fields to include in the serialized output.
        ordering (list): Orders results by 'id'.
    """
    image = ImagesSerializer(read_only=True)
    
    class Meta:
        model = Interiors  # Specifies the model that this serializer will transform
        fields = [
            "id",
            "name",
            "image",
        ]  # Fields that will be included in the serialized output
        ordering = ["id"]  # Default ordering of objects by ID
