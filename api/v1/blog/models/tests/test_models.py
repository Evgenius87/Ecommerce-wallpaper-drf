from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone

from api.v1.blog.models.models import Blog, Tag, BlogCategory


class TagModelTestCase(TestCase):
    """Test suite for the Tag model."""
    
    @classmethod
    def setUpTestData(cls):
        cls.tag_data = {
            'name': 'Technology'
        }

    def test_tag_creation(self):
        """Test that a Tag can be created with required fields."""
        tag = Tag.objects.create(**self.tag_data)
        self.assertEqual(tag.name, self.tag_data['name'])
        
    def test_tag_str_representation(self):
        """Test the string representation of a Tag."""
        tag = Tag.objects.create(**self.tag_data)
        self.assertEqual(str(tag), self.tag_data['name'])
        
    def test_tag_name_uniqueness(self):
        """Test that tag names must be unique."""
        Tag.objects.create(**self.tag_data)
        with self.assertRaises(Exception):
            Tag.objects.create(**self.tag_data)
            
    def test_tag_verbose_names(self):
        """Test verbose names in Meta class."""
        self.assertEqual(Tag._meta.verbose_name, "Tag")
        self.assertEqual(Tag._meta.verbose_name_plural, "Tags")
        self.assertEqual(Tag._meta.db_table, "tag")


class BlogCategoryModelTestCase(TestCase):
    """Test suite for the BlogCategory model."""
    
    @classmethod
    def setUpTestData(cls):
        cls.category_data = {
            'name': 'Technology',
            'slug': 'technology',
            'description': 'Posts about tech'
        }

    def test_category_creation(self):
        """Test that a BlogCategory can be created with required fields."""
        category = BlogCategory.objects.create(**self.category_data)
        self.assertEqual(category.name, self.category_data['name'])
        self.assertEqual(category.slug, self.category_data['slug'])
        self.assertEqual(category.description, self.category_data['description'])
        
    def test_category_str_representation(self):
        """Test the string representation of a BlogCategory."""
        category = BlogCategory.objects.create(**self.category_data)
        self.assertEqual(str(category), self.category_data['name'])
        
    def test_category_name_uniqueness(self):
        """Test that category names must be unique."""
        BlogCategory.objects.create(**self.category_data)
        with self.assertRaises(Exception):
            BlogCategory.objects.create(**self.category_data)
            
    def test_category_verbose_names(self):
        """Test verbose names in Meta class."""
        self.assertEqual(BlogCategory._meta.verbose_name, "Blog Category")
        self.assertEqual(BlogCategory._meta.verbose_name_plural, "Blog Categories")
        self.assertEqual(BlogCategory._meta.db_table, "blog_category")
        self.assertEqual(BlogCategory._meta.ordering, ["name"])


class BlogModelTestCase(TestCase):
    """Test suite for the Blog model."""
    
    @classmethod
    def setUpTestData(cls):
        # Create test data that will be used for all test methods
        cls.category = BlogCategory.objects.create(
            name='Technology',
            slug='tech',
            description='Tech related posts'
        )
        
        cls.tag1 = Tag.objects.create(name='Tech')
        cls.tag2 = Tag.objects.create(name='AI')
        
        cls.blog_data = {
            'title': 'The Future of AI',
            'content': 'AI is evolving rapidly...',
            'is_published': True,
            'slug': 'future-of-ai',
            'category': cls.category
        }

    def setUp(self):
        # Runs before each test method
        self.blog = Blog.objects.create(**self.blog_data)
        self.blog.tags.add(self.tag1, self.tag2)

    def test_blog_creation(self):
        """Test that a Blog can be created with required fields."""
        self.assertEqual(self.blog.title, self.blog_data['title'])
        self.assertEqual(self.blog.content, self.blog_data['content'])
        self.assertTrue(self.blog.is_published)
        self.assertEqual(self.blog.slug, self.blog_data['slug'])
        self.assertEqual(self.blog.category, self.blog_data['category'])
        
    def test_blog_str_representation(self):
        """Test the string representation of a Blog."""
        self.assertEqual(str(self.blog), self.blog_data['title'])
        
    def test_blog_default_values(self):
        """Test default values for Blog fields."""
        self.assertIsNotNone(self.blog.created_at)
        self.assertIsNone(self.blog.published_at)
        self.assertIsNone(self.blog.coverage_photo)
        
    def test_blog_tags_relationship(self):
        """Test many-to-many relationship with Tag."""
        self.assertEqual(self.blog.tags.count(), 2)
        self.assertIn(self.tag1, self.blog.tags.all())
        self.assertIn(self.tag2, self.blog.tags.all())
        
    def test_blog_category_relationship(self):
        """Test foreign key relationship with BlogCategory."""
        self.assertEqual(self.blog.category, self.category)
        self.assertIn(self.blog, self.category.posts.all())
        
    def test_blog_reading_time_calculation(self):
        """Test automatic reading time calculation."""
        # Test with minimal content
        blog = Blog.objects.create(
            title='Short Post',
            content='Short content',
            slug='short-post'
        )
        self.assertEqual(blog.reading_time, 1)
        
        # Test with longer content
        long_content = ' '.join(['word'] * 400)  # 400 words
        blog = Blog.objects.create(
            title='Long Post',
            content=long_content,
            slug='long-post'
        )
        self.assertEqual(blog.reading_time, 2)  # 400/200 = 2 minutes
        
    def test_blog_ordering(self):
        """Test that blogs are ordered by created_at descending."""
        # Create another blog post that is older
        older_blog = Blog.objects.create(
            title='Older Post',
            content='Content',
            slug='older-post'
        )
        # вручну задати старішу дату
        older_blog.created_at = timezone.now() - timezone.timedelta(days=1)
        older_blog.save(update_fields=['created_at'])

        # Оновити `self.blog` на більш пізню дату (не обов’язково, але для надійності)
        self.blog.created_at = timezone.now()
        self.blog.save(update_fields=['created_at'])

        blogs = Blog.objects.all()
        self.assertEqual(list(blogs), sorted(blogs, key=lambda x: x.created_at, reverse=True))
        self.assertEqual(blogs[0], self.blog)  # Newest first
        self.assertEqual(blogs[1], older_blog)  # Older second 

    def test_blog_verbose_names(self):
        """Test verbose names in Meta class."""
        self.assertEqual(Blog._meta.verbose_name, "Blog Post")
        self.assertEqual(Blog._meta.verbose_name_plural, "Blog Posts")
        self.assertEqual(Blog._meta.db_table, "blog")
        self.assertEqual(Blog._meta.ordering, ["-created_at"])
        
    def test_blog_slug_uniqueness(self):
        """Test that blog slugs must be unique."""
        with self.assertRaises(Exception):
            Blog.objects.create(
                title='Duplicate Slug',
                content='Content',
                slug=self.blog_data['slug']
            )

    def test_blog_required_fields(self):
        """Test that required fields are enforced."""
        # Test blank title
        blog = Blog(
            title='',
            content='Some content',
            slug='blank-title'
        )
        with self.assertRaises(ValidationError):
            blog.full_clean()

        # Test blank content
        blog = Blog(
            title='Valid Title',
            content='',
            slug='no-content'
        )
        with self.assertRaises(ValidationError):
            blog.full_clean()

        # Test missing slug
        blog = Blog(
            title='No Slug',
            content='Some content',
            slug=''
        )
        with self.assertRaises(ValidationError):
            blog.full_clean()