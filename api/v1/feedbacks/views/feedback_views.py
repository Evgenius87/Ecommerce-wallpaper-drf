"""Feedback API view for handling user feedback submissions.

This module provides an endpoint for users to submit feedback through a form. The feedback data
is processed and stored using the `FeedbackSerializer`. The view allows public access and
supports form and multipart data uploads.

Attributes:
    serializer_class (FeedbackSerializer): Serializer used to validate and process feedback data.
    permission_classes (list): Permissions required to access this view (allowing any user).
    parser_classes (tuple): Parsers for handling form and multipart data.

Methods:
    create(request, *args, **kwargs):
        Handles feedback submission, validates data, and returns a response message.

Example:
    To submit feedback, send a `POST` request with form data to the endpoint:
        http://localhost:8000/api/v1/feedbacks/

    Example request body:
        {
            "name": "John Doe",
            "email": "johndoe@example.com",
            "message": "I love your service!",
            "service_type": "Consultation"
        }

    Example response:
        {
            "message": "Дякуємо, ми зв'яжемося з вами найближчим часом щодо послуги: Consultation!"
        }
"""
import uuid

from rest_framework import generics, permissions, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiExample

from api.v1.feedbacks.serializers.feedback_serializers import FeedbackSerializer
from api.v1.images.models import Images
from api.v1.storage.actions.upload_action import upload_file
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiResponse

from api.v1.images.serializers.images_serializer import ImagesSerializer


@extend_schema(
    summary="Create Feedback",
    description="Створює новий відгук з контактними даними, повідомленням та опціональним зображенням.",
    request={
        "multipart/form-data": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "example": "Іван",
                    "description": "Ім'я користувача (опціонально)",
                },
                "phone": {
                    "type": "string",
                    "example": "+380501234567",
                    "description": "Телефон у форматі +380XXXXXXXXX (опціонально)",
                },
                "messenger": {
                    "type": "string",
                    "enum": ["TG", "FB"],
                    "example": "TG",
                    "description": "Улюблений месенджер користувача (опціонально)",
                },
                "service_type": {
                    "type": "string",
                    "enum": ["WP", "PA", "FK", "CS"],
                    "example": "WP",
                    "description": "Тип послуги (обов'язково)",
                },
                "resource_link": {
                    "type": "string",
                    "format": "uri",
                    "example": "https://example.com/image.jpg",
                    "description": "Посилання на ресурс/зображення (опціонально)",
                },
                "message": {
                    "type": "string",
                    "example": "Хочу замовити друк фотообоїв.",
                    "description": "Текст повідомлення (опціонально)",
                },
                "uploaded_image": {
                    "type": "string",
                    "format": "binary",
                    "description": "Опціональне зображення (jpg/png, макс. 10MB)",
                },
            },
            "required": ["phone", "service_type"],
        }
    },
    responses={
        201: OpenApiResponse(
            response={
                "type": "object",
                "properties": {
                    "message": {"type": "string"}
                }
            },
            examples=[
                OpenApiExample(
                    "Success Response",
                    value={
                        "message": "Дякуємо, ми зв'яжемося з вами найближчим часом щодо послуги: Printing wallpapers!"
                    }
                )
            ]
        )
    },
)
class FeedbackView(generics.CreateAPIView):
    """
    API view for handling feedback submission.
    """

    serializer_class = FeedbackSerializer
    permission_classes = [permissions.AllowAny]
    parser_classes = (MultiPartParser, FormParser)

    ALLOWED_EXTENSIONS = ['jpg', 'jpeg', 'png', 'svg']

    def create(self, request, *args, **kwargs):
        """Handles the creation of new feedback entries.

        Args:
            request (HttpRequest): The request object containing feedback data.
            *args: Additional positional arguments.
            **kwargs: Additional keyword arguments.

        Returns:
            Response: JSON response with a success message and HTTP 201 status.
        """
        image_file = request.FILES.get('uploaded_image')
        data = request.data.copy()

        if image_file:
            try:
                file_url = upload_file(file=image_file)
                file_extension = image_file.content_type.split("/")[-1] if image_file.content_type else "jpg"
                if file_extension not in self.ALLOWED_EXTENSIONS:
                    return Response(
                    {"message": f"Invalid file format. Allowed formats are: {', '.join(self.ALLOWED_EXTENSIONS)}"},
                    status=status.HTTP_400_BAD_REQUEST
                    )
                image_name = f"{uuid.uuid4().hex[:12]}.{file_extension}"
                image_obj = Images.objects.create(
                    name=image_name,
                    url=file_url,
                    type=file_extension,
                    size=image_file.size
                )
                data['uploaded_image'] = image_obj.id

            except Exception as e:
                return Response(
                    {"error": f"Failed to process image: {str(e)}"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)

        self.perform_create(serializer)

        service_type = serializer.validated_data.get("service_type")
        service_display = dict(serializer.fields['service_type'].choices).get(service_type, service_type)
        message = f"Дякуємо, ми зв'яжемося з вами найближчим часом щодо послуги: {service_display}!"

        return Response({"message": message}, status=status.HTTP_201_CREATED)

