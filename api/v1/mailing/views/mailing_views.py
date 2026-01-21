from rest_framework import generics
from rest_framework import permissions
from rest_framework import status
import logging
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiExample

from api.v1.mailing.services.mailing_services import get_email_handler
from api.v1.mailing.serializers.mailing_serializer import MailingSerializer
from api.v1.mailing.services.email_content import EmailAddress

logger = logging.getLogger(__name__)
@extend_schema(
    summary="Subscribe an email to the mailing list",
    description="This endpoint allows users to subscribe an email to the SendGrid mailing list.",
    request=MailingSerializer,
)
class MailingView(generics.CreateAPIView):
    serializer_class = MailingSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            email_str = serializer.validated_data.get("email")
            # logger.info(f"Attempting to add email: {email_str}")

            try:
                email = EmailAddress(email_str)
                # logger.info(f"EmailAddress object created: {email}")

                email_handler = get_email_handler()
                # logger.info(f"Email handler created: {email_handler}")

                result = email_handler.add_email_to_addressbook(email)
                # logger.info(f"Result from service: {result}")

                return Response(
                    {"message": "Email added to list"}, status=status.HTTP_201_CREATED
                )
            except Exception as err:
                # logger.error(f"Error adding email: {str(err)}", exc_info=True)
                return Response(
                    {"message": f"Failed to add email: {str(err)}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
