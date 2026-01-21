import factory

from api.v1.users.models.models import ManagerModel, User


class UserFactory(factory.django.DjangoModelFactory):
    """
    Factory class for generating User instances with predefined attributes for testing purposes.
    
    This class uses the `factory_boy` library to create `User` objects with default attributes 
    that can be customized for specific use cases. It is typically used for testing or seeding 
    data in the database.

    Attributes:
        username (factory.Sequence): A unique username for each generated user.
        email (factory.LazyAttribute): A generated email address based on the username.
        is_superuser (bool): A flag to indicate whether the user is a superuser. Default is True.
        is_staff (bool): A flag to indicate whether the user is a staff member. Default is True.
        is_active (bool): A flag to indicate whether the user is active. Default is True.
    """
    
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda o: f"{o.username}@example.com")
    is_superuser = True
    is_staff = True
    is_active = True


class ManagerFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = ManagerModel

    manager_email = factory.Faker("email")
    manager_name = factory.Faker("name")
    is_active = True
