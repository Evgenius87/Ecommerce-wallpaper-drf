from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone
from unittest.mock import Mock

from api.v1.reviews.models.models import ReviewEntry, ModerationStatus, validate_file_size
from api.v1.images.models import Images
from api.v1.reviews.factories.review_factories import (
    ReviewEntryFactory,
    ApprovedReviewFactory,
    CompanyReplyFactory,
    ReviewWithImagesFactory,
    BatchReviewFactory,
)


class ValidateFileSizeTest(TestCase):
    def test_valid_file_size(self):
        mock_image = Mock(spec=Images)
        mock_image.size = 5 * 1024 * 1024  # 5MB
        validate_file_size(mock_image)  # Should not raise

    def test_invalid_file_size_exceeds_limit(self):
        mock_image = Mock(spec=Images)
        mock_image.size = 15 * 1024 * 1024
        with self.assertRaises(ValidationError):
            validate_file_size(mock_image)

    def test_invalid_object_type(self):
        with self.assertRaises(ValidationError):
            validate_file_size("not an image")

    def test_edge_case_exactly_10mb(self):
        mock_image = Mock(spec=Images)
        mock_image.size = 10 * 1024 * 1024
        validate_file_size(mock_image)


class ModerationStatusTest(TestCase):
    def test_moderation_status_choices(self):
        self.assertEqual(ModerationStatus.PENDING, "pending")
        self.assertEqual(ModerationStatus.APPROVED, "approved")
        self.assertEqual(ModerationStatus.REJECTED, "rejected")

    def test_moderation_status_values(self):
        self.assertIn("pending", ModerationStatus.values)
        self.assertIn("approved", ModerationStatus.values)
        self.assertIn("rejected", ModerationStatus.values)


class ReviewEntryModelTest(TestCase):
    def test_create_review_with_factory(self):
        review = ReviewEntryFactory()
        self.assertIsNotNone(review.name)
        self.assertIsNotNone(review.email)
        self.assertIsNotNone(review.message)
        self.assertIn(review.moderation_status, ModerationStatus.values)
        if not review.is_company_reply:
            self.assertIsNotNone(review.rating)

    def test_create_company_reply(self):
        parent = ApprovedReviewFactory()
        reply = CompanyReplyFactory(parent=parent)
        self.assertTrue(reply.is_company_reply)
        self.assertEqual(reply.parent, parent)
        self.assertIsNone(reply.rating)

    def test_review_with_images(self):
        review = ReviewWithImagesFactory()
        self.assertGreaterEqual(review.uploaded_images.count(), 1)
        self.assertLessEqual(review.uploaded_images.count(), 3)

    def test_str_representation(self):
        review = ReviewEntryFactory(name="Test", rating=5, city="Kyiv")
        self.assertEqual(str(review), "Test (5★) – Kyiv")

    def test_str_representation_no_city(self):
        review = ReviewEntryFactory(name="Test", rating=4, city=None)
        self.assertEqual(str(review), "Test (4★) – ---")

    def test_review_ordering(self):
        old = ReviewEntryFactory()
        old.created_at = timezone.now() - timezone.timedelta(days=1)
        old.save()
        new = ReviewEntryFactory()
        self.assertEqual(list(ReviewEntry.objects.all())[0], new)

    def test_replies_relationship(self):
        parent = ApprovedReviewFactory()
        reply1 = CompanyReplyFactory(parent=parent)
        reply2 = CompanyReplyFactory(parent=parent)
        self.assertEqual(parent.replies.count(), 2)
        self.assertIn(reply1, parent.replies.all())
        self.assertIn(reply2, parent.replies.all())

    def test_cascade_delete(self):
        parent = ApprovedReviewFactory()
        reply = CompanyReplyFactory(parent=parent)
        reply_id = reply.id
        parent.delete()
        self.assertFalse(ReviewEntry.objects.filter(id=reply_id).exists())


class ReviewEntryValidationTest(TestCase):
    def test_name_max_length_validation(self):
        review = ReviewEntryFactory.build(name="a" * 51)
        with self.assertRaises(ValidationError):
            review.full_clean()

    def test_email_validation(self):
        review = ReviewEntryFactory.build(email="invalid-email")
        with self.assertRaises(ValidationError):
            review.full_clean()

    def test_city_max_length_validation(self):
        review = ReviewEntryFactory.build(city="a" * 101)
        with self.assertRaises(ValidationError):
            review.full_clean()

    def test_rating_bounds_validation(self):
        for rating in [0, 6, -1]:
            review = ReviewEntryFactory.build(rating=rating)
            with self.assertRaises(ValidationError):
                review.full_clean()

    def test_message_length_validation(self):
        review = ReviewEntryFactory.build(message="a" * 1001)
        with self.assertRaises(ValidationError):
            review.full_clean()


class ReviewEntryQuerySetTest(TestCase):
    def setUp(self):
        self.reviews = BatchReviewFactory.create_mixed_moderation_reviews(approved=5, pending=2, rejected=1)

    def test_filter_by_status(self):
        self.assertEqual(ReviewEntry.objects.filter(moderation_status=ModerationStatus.APPROVED).count(), 5)

    def test_company_replies(self):
        parent = ApprovedReviewFactory()
        for _ in range(3):
            CompanyReplyFactory(parent=parent)
        self.assertEqual(ReviewEntry.objects.filter(is_company_reply=True).count(), 3)

    def test_reviews_with_images(self):
        for _ in range(2):
            ReviewWithImagesFactory()
        self.assertGreaterEqual(ReviewEntry.objects.filter(uploaded_images__isnull=False).distinct().count(), 2)


class ReviewEntryPerformanceTest(TestCase):
    def test_bulk_create(self):
        entries = [ReviewEntryFactory.build() for _ in range(50)]
        ReviewEntry.objects.bulk_create(entries)
        self.assertEqual(ReviewEntry.objects.count(), 50)

    def test_select_related_parent(self):
        parent = ApprovedReviewFactory()
        CompanyReplyFactory.create_batch(3, parent=parent)
        with self.assertNumQueries(1):
            replies = ReviewEntry.objects.select_related("parent").filter(is_company_reply=True)
            for r in replies:
                _ = r.parent.name

    def test_prefetch_images(self):
        ReviewWithImagesFactory.create_batch(2)
        with self.assertNumQueries(2):
            reviews = ReviewEntry.objects.prefetch_related("uploaded_images").filter(uploaded_images__isnull=False)
            for r in reviews:
                _ = list(r.uploaded_images.all())
