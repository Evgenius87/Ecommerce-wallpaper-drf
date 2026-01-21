from rest_framework import serializers
from api.v1.reviews.models.models import ReviewEntry
from api.v1.images.serializers.images_serializer import ImagesSerializer
from api.v1.images.models import Images


class ReviewSerializer(serializers.ModelSerializer):
    uploaded_images = ImagesSerializer(many=True, read_only=True)
    
    user_has_voted = serializers.SerializerMethodField() 

    class Meta:
        model = ReviewEntry
        fields = [
            "id", 
            "name", 
            "email", 
            "city", 
            "rating", 
            "message", 
            "created_at",
            "moderation_status", 
            "uploaded_images", 
            "parent", 
            "is_company_reply",
            "helpful_count",
            "user_has_voted",  
        ]
        read_only_fields = ["moderation_status", "created_at", "is_company_reply"]
        extra_kwargs = {
            "email": {"required": True},
            "message": {"max_length": 1000},
            "parent": {"required": False},
            "uploaded_image": {"required": False, "allow_null": True},
        }

    def validate(self, attrs):
        """Загальна валідація"""
        # Обробка parent - якщо 0, то встановлюємо None
        if attrs.get('parent') == 0:
            attrs['parent'] = None
        
        # Валідація зображень - не більше 3, але можна 0
        image_ids = attrs.get('image_ids', [])
        if len(image_ids) > 3:
            raise serializers.ValidationError({
                "image_ids": "Maximum of 3 images allowed."
            })
        
        # Перевіряємо, що зображення існують (тільки якщо є ID)
        if image_ids:
            existing_images_count = Images.objects.filter(id__in=image_ids).count()
            if existing_images_count != len(image_ids):
                raise serializers.ValidationError({
                    "image_ids": "One or more images not found."
                })
        
        return attrs

    def create(self, validated_data):
        """Створення відгуку з можливістю прив'язки зображень"""
        image_ids = validated_data.pop('image_ids', [])
        
        # Створюємо відгук
        review = ReviewEntry.objects.create(**validated_data)
        
        # Прив'язуємо зображення тільки якщо є ID
        if image_ids:
            images = Images.objects.filter(id__in=image_ids)
            review.uploaded_images.set(images)
        
        return review

    def get_user_has_voted(self, obj):
        request = self.context.get("request")
        if request and hasattr(request, "user") and request.user.is_authenticated:
            return obj.voted_users.filter(id=request.user.id).exists()
        return False
 

class CompanyReplySerializer(serializers.ModelSerializer):
    image_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        allow_empty=True,
        default=list
    )

    class Meta:
        model = ReviewEntry
        fields = ["id", "message", "created_at", "image_ids"]
        read_only_fields = ["id", "created_at"]

    def validate_image_ids(self, value):
        """Валідація зображень для відповіді компанії"""
        if len(value) > 3:
            raise serializers.ValidationError("Maximum of 3 images allowed.")
        
        # Перевірка існування зображень (тільки якщо є ID)
        if value:
            existing_images_count = Images.objects.filter(id__in=value).count()
            if existing_images_count != len(value):
                raise serializers.ValidationError("One or more images not found.")
        return value

    def create(self, validated_data):
        image_ids = validated_data.pop('image_ids', [])
        
        # Логіка створення відповіді компанії...
        reply = super().create(validated_data)
        
        # Прив'язка зображень
        if image_ids:
            images = Images.objects.filter(id__in=image_ids)
            reply.uploaded_images.set(images)
        
        return reply
