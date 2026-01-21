import factory
from django.test import TestCase, tag
from rest_framework.test import APIRequestFactory
from rest_framework.exceptions import ValidationError
from datetime import datetime

from api.v1.blog.models.models import Blog, Tag, BlogCategory
from api.v1.blog.serializers.blog_serializers import (
    BlogSerializer,
    TagSerializer,
    BlogCategorySerializer,
    BlogCreateUpdateSerializer,
    TagCreateUpdateSerializer,
    BlogCategoryCreateUpdateSerializer
)
from api.v1.blog.factories.blog_factory import BlogFactory, TagFactory, BlogCategoryFactory, ImageFactory
from api.v1.images.models.models import Images


class BlogCategorySerializerTests(TestCase):
    def setUp(self):
        self.category = BlogCategoryFactory(
            name="Design",
            description="Articles about design"
        )

    @tag("blog", "serializers", "category")
    def test_category_serializer_data(self):
        serializer = BlogCategorySerializer(instance=self.category)
        data = serializer.data

        self.assertEqual(data["id"], self.category.id)
        self.assertEqual(data["name"], "Design")
        self.assertEqual(data["slug"], self.category.slug)
        self.assertEqual(data["description"], "Articles about design")

    @tag("blog", "serializers", "category")
    def test_category_create_serializer(self):
        data = {"name": "New Category", "description": "New description"}
        serializer = BlogCategoryCreateUpdateSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        category = serializer.save()
        
        self.assertEqual(category.name, "New Category")
        self.assertEqual(category.description, "New description")


class TagSerializerTests(TestCase):
    def setUp(self):
        self.tag = TagFactory(name="Python")

    @tag("blog", "serializers", "tag")
    def test_tag_serializer_data(self):
        serializer = TagSerializer(instance=self.tag)
        data = serializer.data

        self.assertEqual(data["id"], self.tag.id)
        self.assertEqual(data["name"], "Python")

    @tag("blog", "serializers", "tag")
    def test_tag_create_serializer(self):
        data = {"name": "Django"}
        serializer = TagCreateUpdateSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        tag = serializer.save()
        
        self.assertEqual(tag.name, "Django")


class BlogSerializerTests(TestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        
        # Clean up existing data
        Tag.objects.all().delete()
        Blog.objects.all().delete()
        BlogCategory.objects.all().delete()
        Images.objects.all().delete()  # Clear existing images
        
        # Create test data with corrected image factory
        self.category = BlogCategoryFactory(name="Technology")
        self.tag1 = TagFactory(name="Python")
        self.tag2 = TagFactory(name="Django")
        self.image = ImageFactory() 
        self.image2 = ImageFactory()
        
        self.blog1 = BlogFactory(
            title="Test Blog",
            content="Blog content",
            is_published=True,
            coverage_photo=self.image,
            category=self.category,
            published_at=datetime.now(),
        )
        self.blog1.tags.set([self.tag1, self.tag2])

        self.blog2 = BlogFactory(
        title="Test Blog 2",
        content="Blog content 2",
        is_published=True,
        coverage_photo=self.image2,
        category=self.category,
        published_at=datetime.now(),
        created_at=datetime.now()  
    )
        self.blog2.tags.set([self.tag1])

    @tag("blog", "serializers", "blog")
    def test_blog_serializer_data(self):
        request = self.factory.get("/")
        serializer = BlogSerializer(instance=self.blog1, context={"request": request})
        data = serializer.data

        self.assertEqual(data["id"], self.blog1.id)
        self.assertEqual(data["title"], "Test Blog")
        self.assertEqual(data["content"], "Blog content")
        self.assertEqual(data["is_published"], True)
        self.assertEqual(data["category"]["id"], self.category.id)
        self.assertEqual(data["category"]["name"], "Technology")
        self.assertEqual(len(data["tags"]), 2)
        self.assertEqual(data["coverage_photo"]["id"], self.image.id)

    @tag("blog", "serializers", "blog")
    def test_blog_create_serializer(self):
        unique_image = ImageFactory()
        data = {
        "title": "New Blog",
        "content": "New content",
        "is_published": True,
        "category": self.category.id,
        "tags": [self.tag1.id, self.tag2.id],
        "coverage_photo": unique_image.id  # Використовуємо нове унікальне зображення
    }
    
        serializer = BlogCreateUpdateSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        blog = serializer.save()
    
        self.assertEqual(blog.title, "New Blog")
        self.assertEqual(blog.content, "New content")
        self.assertEqual(blog.tags.count(), 2)

    @tag("blog", "serializers", "blog")
    def test_blog_create_serializer_without_published_at(self):
        data = {
            "title": "New Blog",
            "content": "New content",
            "is_published": True,
            "category": self.category.id,
            "tags": [self.tag1.id]
        }
        
        serializer = BlogCreateUpdateSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        blog = serializer.save()
        
        self.assertIsNotNone(blog.published_at)

    @tag("blog", "serializers", "blog")
    def test_blog_update_serializer(self):
        new_tag = TagFactory(name="DRF")
        data = {
            "title": "Updated Blog",
            "content": "Updated content",
            "tags": [self.tag1.id, new_tag.id]
        }
        
        serializer = BlogCreateUpdateSerializer(instance=self.blog1, data=data, partial=True)
        self.assertTrue(serializer.is_valid())
        blog = serializer.save()
        
        self.assertEqual(blog.title, "Updated Blog")
        self.assertEqual(blog.tags.count(), 2)
        self.assertTrue(blog.tags.filter(name="DRF").exists())

    @tag("blog", "serializers", "blog")
    def test_blog_serializer_without_required_fields(self):
        data = {
            "content": "Content without title"
        }
        
        serializer = BlogCreateUpdateSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)