from abc import ABC, abstractmethod

from config.settings.email import CLIENT_ID, CLIENT_SECRET

from api.v1.mailing.services.sendpulse_service import SendPulseService
from api.v1.mailing.services.email_service_design import (
EmailHandler,
EmailServiceFactory
)


def get_email_handler(service=SendPulseService, **kwargs) -> EmailHandler:
    """Get a configured email handler instance.

    Args:
        service: Email service class to use. Defaults to SendPulseService.
        **kwargs: Additional arguments for service configuration.

    Returns:
        EmailHandler: Configured email handler instance.
    """
    return EmailServiceFactory.create_email_handler(service_class=service, **kwargs)


