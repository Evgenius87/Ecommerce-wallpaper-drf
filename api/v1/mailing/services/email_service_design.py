import re
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Protocol
from enum import Enum

from config.settings.email import CLIENT_ID, CLIENT_SECRET
from pysendpulse.pysendpulse import PySendPulse


class EmailStatus(Enum):
    """Status codes for email operations."""
    SUCCESS = "success"
    FAILED = "failed"
    PENDING = "pending"


class EmailCredentials(ABC):
    pass


class ContentForSend(ABC):

    @abstractmethod
    def to_dict(self):
        pass


class ContentForSendMaker(ABC):

    @abstractmethod
    def get_content_for_sending(self):
        pass


class BaseEmailService(ABC):
    """Abstract base class for email service implementations.

        Defines the interface that all email service providers must implement.
    """

    @abstractmethod
    def add_email_to_addressbook(self, email: EmailCredentials):
        """Add an email address to the addressbook.

        Args:
            email (str): The email address to add to the addressbook.

        Returns:
            The result of the add operation (implementation-specific).

        Raises:
            NotImplementedError: This method must be implemented by subclasses.
        """
        pass

    @abstractmethod
    def send_email_using_smtp(self, email_content: ContentForSend):
        """Send an email using SMTP protocol.

        Args:
            email_content (object): The EmailContent object to send.

        Returns:
            The result of the send operation (implementation-specific).

        Raises:
            NotImplementedError: This method must be implemented by subclasses.
        """
        pass


class EmailHandler:
    """Handler class for managing user email operations.

    Uses dependency injection to work with different email service implementations.
    Provides a unified interface for email operations regardless of the underlying service.
    """
    def __init__(self, service: BaseEmailService):
        """Initialize the email handler with a specific email service.

        Args:
            service (EmailService): An instance of an EmailService implementation.
        """
        self.__service = service

    @property
    def service(self):
        """Get the current email service instance.
        Returns:
            EmailService: The current email service implementation.
        """
        return self.__service

    @service.setter
    def service(self, service: BaseEmailService):
        """Set a new email service implementation.
        Args:
            service (EmailService): The new email service implementation to use.
        """
        self.__service = service

    def add_email_to_addressbook(self, email: EmailCredentials):
        """Add an email address to the addressbook using the configured service.

        Args:
            email (str): The email address to add.

        Returns:
            The result of the add operation from the underlying service.
        """
        return self.service.add_email_to_addressbook(email)

    def smtp_send_email(self, email_content: ContentForSend):
        """Send an email via SMTP using the configured service.

        Args:
            email_content: The email content object to send.

        Returns:
            The result of the send operation from the underlying service.
        """
        return self.service.send_email_using_smtp(email_content)


class EmailServiceFactory:
    """Factory for creating email service instances."""

    @staticmethod
    def create_service(service_class: type[BaseEmailService]) -> EmailHandler:
        """Create an email service instance from the given class.

        Args:
            service_class: The email service class to instantiate.

        Returns:
            BaseEmailService: An instance of the specified email service.
        """
        return service_class()

    @staticmethod
    def create_email_handler(service_class: type[BaseEmailService], **kwargs) -> EmailHandler:
        """Create an email handler with the specified service.

        Args:
            service_class: The email service class to use.
            **kwargs: Additional arguments to pass to the service constructor.

        Returns:
            EmailHandler: Configured email handler instance with the specified service.

        Raises:
            ValueError: If service_class is not a valid BaseEmailService subclass.
        """
        service = EmailServiceFactory.create_service(service_class,**kwargs)
        return EmailHandler(service)




