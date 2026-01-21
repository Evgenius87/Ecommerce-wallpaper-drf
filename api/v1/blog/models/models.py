from django.db import models
from django.utils.translation import gettext_lazy as _

from api.v1.images.models.models import Images


class BlogCategory(models.Model):
    """
    Model representing a blog category.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_("category__name"),
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name=_("category__slug"),
    )
    description = models.TextField(
        blank=True,
        verbose_name=_("category__description"),
    )

    class Meta:
        db_table = "blog_category"
        verbose_name = _("Blog Category")
        verbose_name_plural = _("Blog Categories")
        ordering = ["name"]

    def __str__(self):
        return self.name


class Tag(models.Model):
    """
    Model representing a tag for blog posts.

    Attributes:
        name (CharField): Unique name of the tag, limited to 100 characters.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_("tag__name"),
    )

    class Meta:
        db_table = "tag"
        verbose_name = _("Tag")
        verbose_name_plural = _("Tags")

    def __str__(self):
        return self.name


class Blog(models.Model):
    """
    Model representing a blog post.

    Attributes:
        title (CharField): Title of the blog post, max length 255 characters.
        content (TextField): Full content of the blog post.
        is_published (BooleanField): Indicates whether the post is published.
        coverage_photo (ImageField): Optional image for the post, stored in 'blogs/' directory.
        created_at (DateTimeField): Timestamp when the post was created.
        published_at (DateTimeField): Timestamp when the post was published.
        tags (ManyToManyField): Relationship to Tag model.
    """
    title = models.CharField(
        max_length=255,
        blank=False,
        verbose_name=_("blog__title"),
    )
    content = models.TextField(
        blank=False,
        verbose_name=_("blog__content"),
    )
    is_published = models.BooleanField(
        default=True,
        verbose_name=_("blog__is_published"),
    )
    coverage_photo = models.OneToOneField(
        Images,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_("blog__coverage_photo"),
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("blog__created_at"),
    )
    published_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_("blog__published_at"),
    )
    category = models.ForeignKey(
        BlogCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="posts",
        verbose_name=_("blog__category"),
    )
    tags = models.ManyToManyField(
        Tag,
        related_name="posts",
        verbose_name=_("blog__tags"),
    )
    reading_time = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        verbose_name=_("blog__reading_time"),
        help_text=_("Estimated reading time in minutes (auto-calculated)"),
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        verbose_name=_("blog__slug"),
    )

    class Meta:
        db_table = "blog"
        verbose_name = _("Blog Post")
        verbose_name_plural = _("Blog Posts")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title}"

    def save(self, *args, **kwargs):
        """Calculate reading time before saving."""
        self.calculate_reading_time()
        super().save(*args, **kwargs)

    def calculate_reading_time(self):
        """Calculate estimated reading time based on content length."""
        words_per_minute = 200
        word_count = len(self.content.split())
        minutes = max(1, round(word_count / words_per_minute))
        self.reading_time = minutes
