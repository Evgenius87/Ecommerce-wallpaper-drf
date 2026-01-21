import os
from rest_framework import serializers
from django.utils import timezone

from drf_spectacular.utils import extend_schema_serializer, OpenApiExample
from api.v1.blog.models.models import Blog, Tag, BlogCategory
from api.v1.images.serializers.images_serializer import ImagesSerializer

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_BUCKET = os.getenv("SUPABASE_STORAGE_BUCKET")


class BlogCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for blog categories.
    Includes all main fields of the model.
    """
    class Meta:
        model = BlogCategory
        fields = ["id", "name", "slug", "description"]
        read_only_fields = ["id", "slug"]


class TagSerializer(serializers.ModelSerializer):
    """
    Serializer for tags.
    Includes the main fields of the model.
    """
    class Meta:
        model = Tag
        fields = ["id", "name"]
        read_only_fields = ["id"]


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            "Blog Example",
            summary="Detailed blog post example",
            description="Full structure of a blog post with all relations.",
            value={
                "id": 1,
                "title": "Color of 2023: How to Combine Colors Successfully",
                "slug": "color-2023",
                "content": "Lorem ipsum dolor sit amet...",
                "is_published": True,
                "coverage_photo": {
                    "id": 1,
                    "name": "my_photo",
                    "type": "png",
                    "url": "https://example.com/image.png",
                    "size": 776026,
                    "uploaded_at": "2025-04-01T13:26:07.537957+03:00",
                    "updated_at": "2025-04-01T13:26:07.537957+03:00"
                },
                "created_at": "2025-01-22T11:11:11+03:00",
                "published_at": "2025-01-22T12:12:12+03:00",
                "category": {
                    "id": 1,
                    "name": "Design",
                    "slug": "design",
                    "description": "Articles about design"
                },
                "tags": [
                    {"id": 1, "name": "design"},
                    {"id": 2, "name": "colors"}
                ],
                "reading_time": 5
            }
        )
    ]
)
class BlogSerializer(serializers.ModelSerializer):
    """
    Main serializer for the Blog model.
    Includes nested serializers and transforms image URLs in content.
    """
    category = BlogCategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    coverage_photo = ImagesSerializer(read_only=True)
    content = serializers.SerializerMethodField()

    class Meta:
        model = Blog
        fields = [
            "id",
            "title",
            "slug",
            "content",
            "is_published",
            "coverage_photo",
            "created_at",
            "published_at",
            "category",
            "tags",
            "reading_time"
        ]
        read_only_fields = [
            "id",
            "slug",
            "created_at",
            "reading_time"
        ]

    def get_content(self, obj):

        return obj.content


class BlogCategoryCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating blog categories.
    """
    class Meta:
        model = BlogCategory
        fields = ["name", "description"]
        extra_kwargs = {
            'name': {'required': True},
            'description': {'required': False}
        }


class TagCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Серіалізатор для створення та оновлення тегів.
    """
    class Meta:
        model = Tag
        fields = ["name"]
        extra_kwargs = {
            'name': {'required': True}
        }


class BlogCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating blog posts.
    Handles tag and category relations via ID.
    """
    tags = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.all(),
        required=False
    )
    category = serializers.PrimaryKeyRelatedField(
        queryset=BlogCategory.objects.all(),
        required=False,
        allow_null=True
    )
    
    class Meta:
        model = Blog
        fields = [
            "title",
            "content",
            "is_published",
            "coverage_photo",
            "published_at",
            "category",
            "tags"
        ]
        extra_kwargs = {
            'published_at': {'required': False},
            'coverage_photo': {'required': False, 'allow_null': True}
        }
        
    def validate(self, data):
        """
        Additional data validation before saving.
        """
        if data.get('is_published') and not data.get('published_at'):
            data['published_at'] = serializers.DateTimeField().to_representation(
                timezone.now() 
            )
        return data
        
    def create(self, validated_data):
        """
        Creates a new blog post and handles related data.
        """
        tags_data = validated_data.pop('tags', [])
        blog = Blog.objects.create(**validated_data)
        blog.tags.set(tags_data)
        return blog
        
    def update(self, instance, validated_data):
        """
        Updates an existing blog post and handles related data.
        """
        tags_data = validated_data.pop('tags', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
            
        if tags_data is not None:
            instance.tags.set(tags_data)
            
        instance.save()
        return instance
