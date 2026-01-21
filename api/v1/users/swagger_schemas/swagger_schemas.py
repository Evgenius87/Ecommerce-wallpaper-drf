from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.generics import RetrieveAPIView
from typing import Any, Dict


def user_update_schema(cls: Any) -> Any:
    """
    Swagger schema decorator for UserPhoneUpdateView.
    Provides comprehensive OpenAPI documentation for phone number update endpoint.

    Args:
        cls (Type[APIView]): The view class to decorate

    Returns:
        Type[APIView]: Decorated view class with Swagger schema
    """
    return extend_schema(
        description="Update the current user's phone number",
        request={
            'type': 'object',
            'properties': {
                'phone': {
                    'type': 'string',
                    'description': 'User phone number'
                },
                'first_name': {
                    'type': 'string',
                    'description': 'User first name'
                },
                'last_name': {
                    'type': 'string',
                    'description': 'User last name'
                }
            },
            'required': ['phone'],
            'example': {'phone': '0971234567'}
        },
        responses={
            200: OpenApiResponse(
                response={
                    'type': 'object',
                    'properties': {
                        'success': {
                            'type': 'boolean',
                            'description': 'Indicates if the phone update was successful'
                        },
                        'message': {
                            'type': 'string',
                            'description': 'Descriptive message about the update result'
                        },
                        'data': {
                            'type': 'object',
                            'properties': {
                                'id': {'type': 'integer'},
                                'username': {'type': 'string'},
                                'email': {'type': 'string'},
                                'phone': {'type': 'string'},
                                'first_name': {'type': 'string'},
                                'last_name': {'type': 'string'}
                            }
                        }
                    }
                },
                description="Phone number updated successfully"
            ),
            400: OpenApiResponse(
                description="Phone number update failed",
                response={
                    'type': 'object',
                    'properties': {
                        'success': {'type': 'boolean', 'example': False},
                        'message': {'type': 'string', 'example': 'Failed to update phone number'},
                        'errors': {'type': 'object'}
                    }
                }
            )
        },
        examples=[
            OpenApiExample(
                'Successful Update',
                value={
                    'success': True,
                    'message': 'Phone number updated successfully',
                    'data': {
                        'id': 1,
                        'username': 'johndoe',
                        'email': 'john@example.com',
                        'phone': '+1234567890',
                        'first_name': 'John',
                        'last_name': 'Doe'
                    }
                },
                response_only=True,
                status_codes=[200]
            ),
            OpenApiExample(
                'Invalid Phone Number',
                value={
                    'success': False,
                    'message': 'Failed to update phone number',
                    'errors': {
                        'phone': ['Phone number cannot be empty.']
                    }
                },
                response_only=True,
                status_codes=[400]
            )
        ]
    )(cls)


def user_retrieve_schema(cls: Any) -> Any:
    """
    Swagger schema decorator for UserView.
    Provides comprehensive OpenAPI documentation for user retrieval endpoint.

    Args:
        cls (Type[RetrieveAPIView]): The view class to decorate

    Returns:
        Type[RetrieveAPIView]: Decorated view class with Swagger schema
    """
    return extend_schema(
        description="Retrieve the current authenticated user's information",
        responses={
            200: OpenApiResponse(
                response={
                    'type': 'object',
                    'properties': {
                        'success': {'type': 'boolean', 'example': True},
                        'data': {
                            'type': 'object',
                            'properties': {
                                'username': {'type': 'string'},
                                'first_name': {'type': 'string'},
                                'last_name': {'type': 'string'},
                                'email': {'type': 'string'},
                                'phone': {'type': 'string'}
                            }
                        }
                    }
                },
                description="Successfully retrieved user information"
            ),
            401: OpenApiResponse(
                description="Authentication required",
                response={
                    'type': 'object',
                    'properties': {
                        'detail': {'type': 'string', 'example': 'Authentication credentials were not provided.'}
                    }
                }
            )
        },
        examples=[
            OpenApiExample(
                'User Information',
                value={
                    'success': True,
                    'data': {
                        'username': 'johndoe',
                        'first_name': 'John',
                        'last_name': 'Doe',
                        'email': 'john@example.com',
                        'phone': '+1234567890'
                    }
                },
                response_only=True,
                status_codes=[200]
            )
        ]
    )(cls)