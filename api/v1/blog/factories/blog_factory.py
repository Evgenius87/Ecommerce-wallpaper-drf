import factory
from django.utils import timezone
from faker import Faker
from api.v1.blog.models.models import Blog, Tag, BlogCategory
from api.v1.images.models.models import Images

fake = Faker()


class BlogCategoryFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating test instances of the BlogCategory model.
    Generates unique category names and slugs with optional descriptions.
    """
    class Meta:
        model = BlogCategory

    name = factory.Sequence(lambda n: f"Category {n}")
    slug = factory.Sequence(lambda n: f"category-{n}")
    description = factory.Faker('paragraph', nb_sentences=1)


class TagFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating test instances of the Tag model.
    Generates unique tag names with sequential numbering.
    """
    class Meta:
        model = Tag
        django_get_or_create = ('name',)  # Avoid duplicates in same test

    name = factory.Sequence(lambda n: f"Tag-{n}")


class ImageFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating test Images (required for coverage_photo).
    Updated to match actual Images model fields.
    """
    class Meta:
        model = Images

    name = factory.Sequence(lambda n: f"image-{n}")
    type = factory.Faker('file_extension')
    url = factory.Faker('url')
    size = factory.Faker('random_number', digits=6)
    uploaded_at = factory.LazyFunction(timezone.now)
    updated_at = factory.LazyFunction(timezone.now)


class BlogFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating test instances of the Blog model.
    Generates comprehensive blog posts with:
    - Random titles and content
    - Optional publication status
    - Automatic reading time calculation
    - Related tags and categories
    """
    class Meta:
        model = Blog

    title = factory.Faker('sentence', nb_words=6)
    content = factory.Faker('text', max_nb_chars=2000)
    slug = factory.Sequence(lambda n: f"blog-post-{n}")
    is_published = factory.Faker('boolean', chance_of_getting_true=75)
    created_at = factory.LazyFunction(timezone.now)
    published_at = factory.Maybe(
        'is_published',
        factory.LazyFunction(timezone.now),
        None
    )
    category = factory.SubFactory(BlogCategoryFactory)
    coverage_photo = factory.SubFactory(ImageFactory)

    @factory.post_generation
    def tags(self, create, extracted, **kwargs):
        if not create:
            return

        if extracted:
            # Use provided tags
            for tag in extracted:
                self.tags.add(tag)
        else:
            # Create default tags if none provided
            self.tags.add(
                TagFactory(),
                TagFactory()
            )

    @factory.lazy_attribute
    def reading_time(self):
        """Calculate reading time based on content length."""
        word_count = len(self.content.split())
        return max(1, round(word_count / 200))  # 200 words per minute