import re

from dataclasses import dataclass
from django.utils.translation import gettext_lazy as _
from rest_framework.reverse import reverse

from api.v1.mailing.services.email_service_design import EmailCredentials, ContentForSend,ContentForSendMaker
from api.v1.orders.models.models import Order
from api.v1.users.models.models import ManagerModel


class EmailValidationError(Exception):
    """Raised when email validation fails."""
    pass


class AddressbookNotFoundError(Exception):
    """Raised when no addressbook is found."""
    pass


class EmailServiceError(Exception):
    """Base exception for email service operations."""
    pass


class EmailContentError(Exception):
    '''Base exception for email content generation.'''
    pass


@dataclass
class EmailAddress(EmailCredentials):
    """Value object representing a validated email address."""

    address: str

    def __post_init__(self):
        """Validate email address on initialization."""
        if not self._is_valid_email(self.address):
            raise EmailValidationError(f"Invalid email address: {self.address}")

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """Validate email format using regex.

        Args:
            email: Email address to validate.

        Returns:
            bool: True if email is valid, False otherwise.
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    def __str__(self) -> str:
        return self.address


class EmailContent(ContentForSend):
    """Container for email message content and metadata.

        Attributes:
            subject: Email subject line.
            html: HTML version of the email body.
            text: Plain text version of the email body.
            from_email: Sender email address as a dictionary.
            to_email: List of recipient email addresses as dictionaries.
            bcc: List of BCC recipient email addresses as dictionaries.
            template: Template configuration as a list of dictionaries.
        """
    # attributes useed for sending via email service
    subject: str = None
    html: str = None
    text: str = None
    from_email: dict = None
    to_email: list[dict] = None
    bcc: list[dict] = None
    template: list[dict] = None
    #additional attributes used for sending via smtp server
    body = ""
    attachments = None
    headers = None
    cc = None
    reply_to = None

    def __init__(self, **kwargs):
        """Initialize EmailContent with keyword arguments.

            Args:
                **kwargs: Arbitrary keyword arguments matching class attributes.
            """
        for key, value in kwargs.items():
            if key == "from":
                self.from_email = value
            if key == "to":
                self.to_email = value
            setattr(self, key, value)

    def __str__(self):
        """Return string representation of the email content.

            Returns:
                str: String representation of the email content dictionary.
            """
        return str(self.to_dict())

    def __repr__(self):
        """Return detailed string representation for debugging.

        Returns:
            str: Detailed representation of the EmailContent object.
        """
        return f"EmaiContent({self.to_dict()}"

    def __iter__(self):
        """Iterate over non-empty email content fields.

        Yields:
            tuple: Key-value pairs of non-empty email content fields.
        """
        for key, value in self.to_dict().items():
            if not value:
                continue
            yield key, value

    def to_dict(self):
        """Convert email content to dictionary format.

        Returns:
            dict: Dictionary containing all email content fields.
        """
        return {
            "subject": self.subject,
            "html": self.html,
            "text": self.text,
            "from": self.from_email,
            "to": self.to_email,
            "bcc": self.bcc,
            "template": self.template,
            "body": self.body,
            "attachments": self.attachments,
            "headers": self.headers,
            "cc": self.cc,
            "reply_to": self.reply_to,
        }


class EmailContentMaker(ContentForSendMaker):

    email_content = EmailContent
    manager_model = ManagerModel

    def __init__(self, order: Order, request):
        self.order = order
        self.request = request

    def get_list_of_email_objects(self) -> list[dict]:

        managers_emails = self.manager_model.get_active_managers_emails()
        result = []
        for i in managers_emails:
            temporary = {'email': i, 'name': (i.split("@"))[0]}
            result.append(temporary)

        return result

    def get_order_pdf_url(self) -> str:
        return self.request.build_absolute_uri(
            reverse('create_pdf', kwargs={'order_id': self.order.id})
        )

    def get_message_to_menager(self) -> str:
        message = _(
            "номер замовлення №{order_id}\n"
            "телефон замовника: {order_phone}\n"
            "швидке замовлення: {order_status}\n"
            "сума: {order_price}\n\n"
            "завантажити замовлення в PDF: {pdf_url}\n"
        ).format(
            order_id=self.order.id,
            order_phone=self.order.metadata.get("phone"),
            order_status=self.order.is_quick_order,
            order_price=self.order.total_price,
            pdf_url=self.get_order_pdf_url(),
        )
        return message

    def get_subject(self) -> str:
        return _("нове замовлення №{order_id}").format(order_id=self.order.id)

    def get_template(self):
        return {
                "id": 60669,
                "variables": {
                    "name": "John"
                }}

    def get_html(self):
        return "PHA+RXhhbXBsZSB0ZXh0PC9wPg=="

    def get_content_for_sending(self) -> EmailContent:

        data = {
            'subject': self.get_subject(),
            "template": self.get_template(),
            'html': self.get_html(),
            'text': self.get_message_to_menager(),
            'from': {'name': 'John Doe', 'email': 'support@art-dealer.com'},
            'to': self.get_list_of_email_objects(),
            'bcc': [
                {'name': 'Richard Roe', 'email': 'support@art-dealer.com'}
            ]
        }

        return self.email_content(**data)


