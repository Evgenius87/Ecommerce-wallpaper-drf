from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import SessionAuthentication
from rest_framework.generics import RetrieveAPIView

from api.v1.users.serializers.user_serializers import UserUpdateSerializer, UserSerializer
from django.contrib.auth import get_user_model
from api.v1.users.services.auth0backend import Auth0Authentication
from api.v1.users.swagger_schemas.swagger_schemas import user_retrieve_schema, user_update_schema

User = get_user_model()

@user_update_schema
class UserUpdateView(APIView):
    """
    API endpoint for updating user information.

    This view allows authenticated users to update their phone number,
    first name, and last name. It accepts PATCH requests with any combination
    of 'phone', 'first_name', and 'last_name' fields in the request body.

    Authentication is required for this endpoint.
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [Auth0Authentication, SessionAuthentication]

    def patch(self, request, *args, **kwargs):
        """
        Handle PATCH request to update user information.

        Args:
            request (Request): The request object containing the user data.

        Returns:
            Response: A response object with the updated user data or error messages.
        """
        user = request.user
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            return Response({
                "success": True,
                "message": "User information updated successfully",
                "data": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "phone": user.phone,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                }
            }, status=status.HTTP_200_OK)

        return Response({
            "success": False,
            "message": "Failed to update user information",
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)



@user_retrieve_schema
class UserView(RetrieveAPIView):
    """
    API endpoint for retrieving information about the current authenticated user.

    This view returns the details of the currently authenticated user.
    It accepts GET requests and requires authentication.
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [Auth0Authentication, SessionAuthentication]
    serializer_class = UserSerializer

    def get_object(self):
        """
        Return the current authenticated user.

        Returns:
            User: The currently authenticated user.
        """
        return self.request.user

    def retrieve(self, request, *args, **kwargs):
        """
        Handle GET request to retrieve user data.

        Args:
            request (Request): The request object.

        Returns:
            Response: A response object with the user data.
        """
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            "success": True,
            "data": serializer.data
        }, status=status.HTTP_200_OK)

