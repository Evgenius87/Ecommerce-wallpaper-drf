import factory
from factory import fuzzy
from django.utils import timezone
from faker import Faker
from api.v1.reviews.models.models import ReviewEntry, ModerationStatus
from api.v1.images.models import Images

fake = Faker()


class ImageFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating test Images.
    """
    class Meta:
        model = Images

    name = factory.Sequence(lambda n: f"image-{n}")
    type = factory.Faker('file_extension')
    url = factory.Faker('url')
    size = factory.Faker('random_int', min=1000, max=5 * 1024 * 1024)
    uploaded_at = factory.LazyFunction(timezone.now)
    updated_at = factory.LazyFunction(timezone.now)


class ReviewEntryFactory(factory.django.DjangoModelFactory):
    """
    Base factory for ReviewEntry instances.
    """
    class Meta:
        model = ReviewEntry

    name = factory.Faker('name')
    email = factory.Faker('email')
    city = factory.Faker('city')
    rating = fuzzy.FuzzyInteger(1, 5)
    message = factory.Faker('text', max_nb_chars=800)
    moderation_status = fuzzy.FuzzyChoice(ModerationStatus.values)
    is_company_reply = False
    parent = None
    created_at = factory.LazyFunction(timezone.now)

    @factory.post_generation
    def uploaded_images(self, create, extracted, **kwargs):
        if not create:
            return
        if extracted:
            for img in extracted:
                self.uploaded_images.add(img)
        else:
            for _ in range(fuzzy.FuzzyInteger(0, 3).fuzz()):
                self.uploaded_images.add(ImageFactory())


class ApprovedReviewFactory(ReviewEntryFactory):
    moderation_status = ModerationStatus.APPROVED


class PendingReviewFactory(ReviewEntryFactory):
    moderation_status = ModerationStatus.PENDING


class RejectedReviewFactory(ReviewEntryFactory):
    moderation_status = ModerationStatus.REJECTED


class CompanyReplyFactory(ReviewEntryFactory):
    """
    Factory for company replies (requires parent).
    """
    is_company_reply = True
    rating = None
    moderation_status = ModerationStatus.APPROVED
    parent = factory.SubFactory(ApprovedReviewFactory)


class ReviewWithImagesFactory(ApprovedReviewFactory):
    """
    Factory that generates reviews with 1–3 images.
    """
    @factory.post_generation
    def uploaded_images(self, create, extracted, **kwargs):
        if not create:
            return
        images = extracted or [ImageFactory() for _ in range(fuzzy.FuzzyInteger(1, 3).fuzz())]
        for img in images:
            self.uploaded_images.add(img)


class ReviewWithoutRatingFactory(ApprovedReviewFactory):
    rating = None


class LongMessageReviewFactory(ApprovedReviewFactory):
    message = factory.Faker('text', max_nb_chars=1000)


class ShortMessageReviewFactory(ApprovedReviewFactory):
    message = factory.Faker('sentence', nb_words=6)


class ReviewFromKyivFactory(ApprovedReviewFactory):
    city = 'Kyiv'


class HighRatingReviewFactory(ApprovedReviewFactory):
    rating = fuzzy.FuzzyInteger(4, 5)


class LowRatingReviewFactory(ApprovedReviewFactory):
    rating = fuzzy.FuzzyInteger(1, 2)


class ReviewTreeFactory(ApprovedReviewFactory):
    """
    Creates a review with 1–2 replies from the company.
    """
    @factory.post_generation
    def replies(self, create, extracted, **kwargs):
        if not create:
            return
        if extracted:
            for reply_data in extracted:
                CompanyReplyFactory(parent=self, **reply_data)
        else:
            for _ in range(fuzzy.FuzzyInteger(1, 2).fuzz()):
                CompanyReplyFactory(parent=self)


class BatchReviewFactory:
    """
    Helper for creating batches of reviews.
    """

    @staticmethod
    def create_review_batch(count=10, factory_class=ApprovedReviewFactory, **kwargs):
        return [factory_class(**kwargs) for _ in range(count)]

    @staticmethod
    def create_mixed_moderation_reviews(approved=5, pending=3, rejected=2):
        return (
            ApprovedReviewFactory.create_batch(approved) +
            PendingReviewFactory.create_batch(pending) +
            RejectedReviewFactory.create_batch(rejected)
        )

    @staticmethod
    def create_rating_distribution_reviews():
        return [ApprovedReviewFactory(rating=r) for r in range(1, 6) for _ in range(2)]

    @staticmethod
    def create_reviews_with_cities(cities=None):
        cities = cities or ['Kyiv', 'Lviv', 'Kharkiv', 'Odesa', 'Dnipro']
        return [ApprovedReviewFactory(city=city) for city in cities for _ in range(2)]


class TraitMixin:
    """
    Traits for flexible factories.
    """
    class Params:
        ukrainian_city = factory.Trait(
            city=fuzzy.FuzzyChoice(['Kyiv', 'Lviv', 'Odesa', 'Dnipro'])
        )
        high_rating = factory.Trait(
            rating=fuzzy.FuzzyInteger(4, 5)
        )
        low_rating = factory.Trait(
            rating=fuzzy.FuzzyInteger(1, 2)
        )
        long_message = factory.Trait(
            message=factory.Faker('text', max_nb_chars=950)
        )
        short_message = factory.Trait(
            message=factory.Faker('sentence', nb_words=5)
        )


class FlexibleReviewFactory(TraitMixin, ReviewEntryFactory):
    """Flexible factory with multiple traits."""
    pass
