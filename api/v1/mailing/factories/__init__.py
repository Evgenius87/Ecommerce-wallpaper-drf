"""
A package for generating fake mailing data using the Factory Boy and Faker libraries.
Provides tools for easily generating mock email addresses for testing.
"""

# Import the factory class so users can access it directly from the package
from .mailing_factory import MailingFactory

# Define __all__ to specify what is accessible when using `from <package> import *`
__all__ = ["MailingFactory"]