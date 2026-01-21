import unittest
from unittest.mock import Mock, patch, MagicMock
from rest_framework.test import APITestCase

from api.v1.mailing.services.email_service_design import (
    BaseEmailService,
    EmailHandler,
    EmailServiceFactory,
    EmailStatus
)
from api.v1.mailing.services.email_content import EmailContent,EmailAddress, EmailValidationError
from api.v1.mailing.services.sendpulse_service import SendPulseService
from api.v1.mailing.services.mailing_services import get_email_handler


class TestEmailAddress(unittest.TestCase):

    def test_valid_email(self):
        email = EmailAddress("test@example.com")
        self.assertEqual(str(email), "test@example.com")

    def test_invalid_email_raises_error(self):
        with self.assertRaises(EmailValidationError):
            EmailAddress("invalid-email")

    def test_email_without_at(self):
        with self.assertRaises(EmailValidationError):
            EmailAddress("testexample.com")


class TestEmailContent(unittest.TestCase):

    def test_email_content_initialization(self):
        content = EmailContent(
            subject="Test Subject",
            html="<p>Test</p>",
            text="Test"
        )
        self.assertEqual(content.subject, "Test Subject")
        self.assertEqual(content.html, "<p>Test</p>")
        self.assertEqual(content.text, "Test")

    def test_to_dict(self):
        content = EmailContent(subject="Test")
        result = content.to_dict()
        self.assertIn("subject", result)
        self.assertEqual(result["subject"], "Test")

    def test_iteration_skips_empty_values(self):
        content = EmailContent(subject="Test", html=None)
        items = dict(content)
        self.assertIn("subject", items)
        self.assertNotIn("html", items)


class TestEmailHandler(unittest.TestCase):

    def setUp(self):
        """Підготовка mock сервісу"""
        self.mock_service = Mock(spec=BaseEmailService)
        self.handler = EmailHandler(self.mock_service)

    def test_add_email_to_addressbook(self):
        email = EmailAddress("test@example.com")
        self.mock_service.add_email_to_addressbook.return_value = {"success": True}

        result = self.handler.add_email_to_addressbook(email)

        self.mock_service.add_email_to_addressbook.assert_called_once_with(email)
        self.assertEqual(result, {"success": True})

    def test_smtp_send_email(self):
        content = EmailContent(subject="Test", text="Body")
        self.mock_service.send_email_using_smtp.return_value = {"status": "sent"}

        result = self.handler.smtp_send_email(content)

        self.mock_service.send_email_using_smtp.assert_called_once_with(content)
        self.assertEqual(result, {"status": "sent"})

    def test_service_property(self):
        new_service = Mock(spec=BaseEmailService)
        self.handler.service = new_service
        self.assertEqual(self.handler.service, new_service)


class TestEmailServiceFactory(unittest.TestCase):

    def test_create_service(self):
        mock_class = Mock(return_value=Mock(spec=BaseEmailService))
        service = EmailServiceFactory.create_service(mock_class)
        mock_class.assert_called_once()

    @patch('api.v1.mailing.services.email_service_design.EmailServiceFactory.create_service')
    def test_create_email_handler(self, mock_create):
        mock_service = Mock(spec=BaseEmailService)
        mock_create.return_value = mock_service
        mock_class = Mock()

        handler = EmailServiceFactory.create_email_handler(mock_class)

        self.assertIsInstance(handler, EmailHandler)
        mock_create.assert_called_once()


class TestSendPulseService(unittest.TestCase):
    @patch('api.v1.mailing.services.sendpulse_service.PySendPulse')
    @patch('api.v1.mailing.services.sendpulse_service.CLIENT_ID', 'test_id')
    @patch('api.v1.mailing.services.sendpulse_service.CLIENT_SECRET', 'test_secret')
    @patch('api.v1.mailing.services.sendpulse_service.ADRESSBOOK_ID', 123)
    def test_initialization(self, mock_sendpulse):
        service = SendPulseService()
        self.assertIsNotNone(service.service)
        self.assertEqual(service.default_addressbook_id, 123)

    @patch('api.v1.mailing.services.sendpulse_service.PySendPulse')
    @patch('api.v1.mailing.services.sendpulse_service.ADRESSBOOK_ID', 123)
    def test_add_email_to_addressbook(self, mock_sendpulse):
        mock_instance = MagicMock()
        mock_instance.add_emails_to_addressbook.return_value = {"success": True}
        mock_sendpulse.return_value = mock_instance

        service = SendPulseService()
        email = EmailAddress("test@example.com")
        result = service.add_email_to_addressbook(email)

        mock_instance.add_emails_to_addressbook.assert_called_once()
        self.assertEqual(result, {"success": True})

    @patch('api.v1.mailing.services.sendpulse_service.PySendPulse')
    @patch('api.v1.mailing.services.sendpulse_service.ADRESSBOOK_ID', 123)
    def test_send_email_using_smtp(self, mock_sendpulse):
        mock_instance = MagicMock()
        mock_instance.smtp_send_mail.return_value = {"status": "sent"}
        mock_sendpulse.return_value = mock_instance

        service = SendPulseService()
        content = EmailContent(subject="Test", text="Body")
        result = service.send_email_using_smtp(content)

        mock_instance.smtp_send_mail.assert_called_once()
        self.assertEqual(result, {"status": "sent"})

    @patch('api.v1.mailing.services.sendpulse_service.PySendPulse')
    @patch('api.v1.mailing.services.sendpulse_service.ADRESSBOOK_ID', None)
    def test_get_email_addressbook_id(self, mock_sendpulse):
        mock_instance = MagicMock()
        mock_instance.get_list_of_addressbooks.return_value = [{"id": 456}]
        mock_sendpulse.return_value = mock_instance

        service = SendPulseService()
        addressbook_id = service.get_email_addressbook_id()

        self.assertEqual(addressbook_id, 456)


class TestMailingServices(unittest.TestCase):

    @patch('api.v1.mailing.services.mailing_services.EmailServiceFactory.create_email_handler')
    def test_get_email_handler_default(self, mock_create):
        mock_handler = Mock(spec=EmailHandler)
        mock_create.return_value = mock_handler

        handler = get_email_handler()

        mock_create.assert_called_once()
        self.assertEqual(handler, mock_handler)

    @patch('api.v1.mailing.services.mailing_services.EmailServiceFactory.create_email_handler')
    def test_get_email_handler_custom_service(self, mock_create):
        mock_handler = Mock(spec=EmailHandler)
        mock_create.return_value = mock_handler
        custom_service = Mock()
        handler = get_email_handler(service=custom_service, test_param="value")
        mock_create.assert_called_once_with(service_class=custom_service, test_param="value")


class TestEmailStatusEnum(unittest.TestCase):

    def test_email_status_values(self):
        self.assertEqual(EmailStatus.SUCCESS.value, "success")
        self.assertEqual(EmailStatus.FAILED.value, "failed")
        self.assertEqual(EmailStatus.PENDING.value, "pending")

