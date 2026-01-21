from pysendpulse.pysendpulse import PySendPulse
import logging

from config.settings.email import CLIENT_ID, CLIENT_SECRET, ADRESSBOOK_ID
from api.v1.mailing.services.email_service_design import BaseEmailService
from api.v1.mailing.services.email_content import EmailAddress, EmailContent


class SendPulseService(BaseEmailService):
    """SendPulse email service implementation.

    Provides email operations using the SendPulse API, including
    addressbook management and SMTP email sending.

    Attributes:
        service: PySendPulse API client instance.
        default_addressbook_id: Default addressbook ID for email operations.
    """
    def __init__(self):
        """Initialize SendPulseService with API credentials.

        Logs initialization details for debugging purposes.
        """
        self.__client_id = CLIENT_ID
        self.__client_secret = CLIENT_SECRET
        self.service = PySendPulse(self.__client_id, self.__client_secret)
        self.default_addressbook_id = ADRESSBOOK_ID

    def add_email_to_addressbook(self, email: EmailAddress):
        """Add an email address to the SendPulse addressbook.

        If no default addressbook is configured, automatically fetches
        the first available addressbook.

        Args:
            email: The EmailAddress object to add to the addressbook.

        Returns:
            dict: Result from SendPulse API containing operation status.

        Raises:
            Exception: If the SendPulse API request fails.
        """
        if not self.default_addressbook_id:
            self.default_addressbook_id = self.get_email_addressbook_id()

        email_list = [email.address]

        try:
            result = self.service.add_emails_to_addressbook(self.default_addressbook_id, email_list)
            return result
        except Exception as e:
            raise

    def get_email_addressbooks(self):
        """Retrieve a list of email addressbooks from SendPulse.

        Returns:
            list: A list of addressbook dictionaries with offset=5 and limit=2.
        """
        addressbook_list = self.service.get_list_of_addressbooks()
        return addressbook_list

    def get_email_addressbook_id(self):
        """Get the ID of the first available addressbook.

        Returns:
            int or None: The ID of the first addressbook, or None if no addressbooks exist.
        """
        addressbook_list = self.get_email_addressbooks()
        if addressbook_list:
            return addressbook_list[0].get("id")
#

    def send_email_using_smtp(self, email_content: EmailContent):
        """Send an email using SendPulse SMTP service.

        Args:
            email_content: The email content object containing message details.

        Returns:
            The result from SendPulse SMTP API after sending the email.
        """
        result = self.service.smtp_send_mail(email_content.to_dict())
        print(result)
        return result

