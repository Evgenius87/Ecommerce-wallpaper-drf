"""
Factory module for generating test data for FeedbackEntry model.

This module uses Factory Boy and Faker to create realistic test data for the FeedbackEntry model.
The factory generates random names, phone numbers, messages, service types, resource links,
messenger platforms, and uploaded images for use in tests.

Classes:
    FeedbackFactory: Factory for creating instances of the FeedbackEntry model.

Functions:
    generate_phone_number(): Generates a random phone number in international format.
"""
import factory
from django.utils import timezone
from faker import Faker

from api.v1.feedbacks.models.models import FeedbackEntry, MessengerChoices, ServiceChoices
from api.v1.images.factories.image_factories import ImageFactory

fake = Faker()


def generate_phone_number():
    """
    Generate a random phone number in international format.

    Returns:
        str: A randomly generated phone number in the format '+###########'.
    """
    return fake.numerify("+###########")


class FeedbackFactory(factory.django.DjangoModelFactory):
    """
    Factory for creating test instances of the FeedbackEntry model.

    Attributes:
        name (str): Randomly generated name of the feedback sender.
        phone (str): Randomly generated phone number in international format.
        message (str): Randomly generated feedback message (up to 500 characters).
        service_type (str): Randomly selected service type from ServiceChoices.
        resource_link (str): Randomly generated URL link.
        messenger (str): Randomly selected messenger platform from MessengerChoices.
        uploaded_image (ImageField): Fake uploaded image with a default file name.
        created_at (datetime): Timestamp of feedback creation, set to the current time.
    """
    
    class Meta:
        model = FeedbackEntry

    name = factory.Faker("name")
    phone = factory.LazyFunction(generate_phone_number)
    message = factory.Faker("text", max_nb_chars=500)
    service_type = factory.Iterator(ServiceChoices.values)
    resource_link = factory.Faker("url")
    messenger = factory.Iterator(MessengerChoices.values)
    uploaded_image = factory.SubFactory(ImageFactory)
    created_at = factory.LazyFunction(timezone.now)
