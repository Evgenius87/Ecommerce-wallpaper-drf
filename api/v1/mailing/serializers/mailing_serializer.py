from rest_framework import serializers
from drf_spectacular.utils import extend_schema_serializer, OpenApiExample


@extend_schema_serializer(
    examples=[
        OpenApiExample(
            name="Valid email example",
            description="A valid email for adding to mailing list",
            value={"email": "user@example.com"},
        ),
        OpenApiExample(
            name="Invalid email example",
            description="An invalid email format",
            value={"email": "not-an-email"},
        ),
    ]
)
class MailingSerializer(serializers.Serializer):
    """
    MailingSerializer is used to validate and serialize email data
    for API input/output. It ensures that the provided email field
    is present and contains a valid email address format.
    """
    # Define the email field as required and enforce a valid
    email = serializers.EmailField(required=True)
