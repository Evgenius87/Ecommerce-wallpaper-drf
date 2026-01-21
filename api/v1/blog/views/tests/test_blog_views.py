from django.urls import reverse
from django.test import tag
from rest_framework import status
from rest_framework.test import APITestCase
from django.utils import timezone
from datetime import timedelta

from api.v1.blog.models.models import Blog, Tag
from api.v1.blog.factories.blog_factory import BlogFactory, TagFactory


class BlogTestCase(APITestCase):
    def setUp(self):
        Tag.objects.all().delete()
        Blog.objects.all().delete()

    @tag("blog", "views")
    def test_get_blog_posts_list_successful(self):
        """GET request returns a list of published blog posts."""
        blog = BlogFactory(is_published=True)
        BlogFactory(is_published=False) 

        url = reverse("blog_list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 1)
        self.assertEqual(response.data["result"][0]["title"], blog.title)

    @tag("blog", "views")
    def test_blog_posts_are_ordered_by_created_at_desc(self):
        """Blog posts are returned in descending order by created_at."""
        older_blog = BlogFactory(is_published=True)
        newer_blog = BlogFactory(is_published=True)

        # Update creation dates
        older_blog.created_at = timezone.now() - timedelta(days=1)
        older_blog.save()
        newer_blog.created_at = timezone.now()
        newer_blog.save()

        # Make request with pagination parameter
        url = reverse("blog_list")
        response = self.client.get(url, {"limit": 100})  # Get all posts
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total"], 2)  # Check total count
        self.assertEqual(len(response.data["result"]), 1)  # Check page count
        
        # Check order
        self.assertEqual(response.data["result"][0]["id"], newer_blog.id)

    @tag("blog", "views")
    def test_get_blog_posts_list_filter_by_tag(self):
        """Filtering blog posts by tags."""
        tag_tech = TagFactory(name="Tech")
        tag_ai = TagFactory(name="AI")

        blog1 = BlogFactory(is_published=True, tags=[tag_tech])
        BlogFactory(is_published=True, tags=[tag_ai])  # Should not be in results

        url = reverse("blog_list")
        response = self.client.get(url, {"tags": "Tech"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["result"]), 1)
        self.assertEqual(response.data["result"][0]["title"], blog1.title)

    @tag("blog", "views")
    def test_get_blog_post_detail_successful(self):
        """Retrieving a specific post by ID."""
        blog = BlogFactory(is_published=True)
        url = reverse("post_detail", kwargs={"id": blog.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], blog.title)

    @tag("blog", "views")
    def test_get_nonexistent_blog_post_returns_404(self):
        """Request for a non-existent post returns 404."""
        url = reverse("post_detail", kwargs={"id": 9999})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    @tag("blog", "views")
    def test_post_method_not_allowed_on_list_view(self):
        """POST requests to blog list are not allowed."""
        url = reverse("blog_list")
        response = self.client.post(url, data={})

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

class TagTestCase(APITestCase):
    def setUp(self):
        Tag.objects.all().delete()

    @tag("tag", "views")
    def test_get_tag_list(self):
        """GET request returns a list of all tags."""
        tag1 = TagFactory(name="AI")
        tag2 = TagFactory(name="Health")

        url = reverse("tag_list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        tag_names = [tag["name"] for tag in response.data]
        self.assertIn("AI", tag_names)
        self.assertIn("Health", tag_names)