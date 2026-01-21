import jwt
import requests

from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from requests import RequestException
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import NotAuthenticated

from config.settings import auth


jwt_client = jwt.PyJWKClient(auth.JWT_AUTH["JWK_URL"], cache_keys=True)
User = get_user_model()


class Auth0Authentication(BaseAuthentication):
    """
    Custom authentication class for verifying JWT tokens issued by Auth0.

    This class is responsible for authenticating requests by verifying the JWT token
    sent in the Authorization header. It interacts with Auth0 to authenticate the user
    and fetch additional user information.

    The flow:
    1. Extracts the JWT token from the `Authorization` header of the request.
    2. Verifies the token using the public JWK key from Auth0.
    3. If the user doesn't exist, creates a new user and updates user information from Auth0.

    Attributes:
        authenticate(request): Method that authenticates a request by verifying the JWT token.
        get_jwt_key(token): Retrieves the public key used to verify the JWT token.
        authenticate_with_auth0(token): Verifies the token and decodes it to extract user info.
        get_user_info_from_auth0(token, auth0_id): Fetches user information from Auth0 using the decoded JWT.
        update_user_info(user, token, auth0_id): Updates the user information in the database with data from Auth0.
    """

    def authenticate(self, request):
        """
        Authenticate the user based on the JWT token in the Authorization header.

        The method first checks for the presence of the 'Authorization' header and
        verifies it contains a valid Bearer token. If the token is valid, it will either
        retrieve an existing user or create a new one in the database. The user's information
        is then updated with additional data from Auth0.

        Args:
            request (HttpRequest): The incoming HTTP request containing the Authorization header.

        Returns:
            tuple: A tuple of the authenticated user and `None` (for authentication classes
                   that do not require a custom authentication context).
            None: If the token is missing or invalid, the request is considered unauthenticated.
        """
        auth_header = get_authorization_header(request).split()

        if not auth_header or auth_header[0].lower() != b"bearer":
            return None
        if len(auth_header) < 2:
            return None

        token = auth_header[1].decode("utf-8")
        self.authenticate_with_auth0(token)
        user_info = self.get_user_info_from_auth0(token)

        default_name = user_info.get("nickname") or user_info.get("name", "").split("@")[0]
        user, created = User.objects.get_or_create(
            auth0_id=user_info["sub"],
            defaults={
                'username': user_info.get("nickname"),
                'email': user_info.get('email'),
                'first_name': user_info.get('given_name') or default_name,
                'last_name': user_info.get('family_name') or "",

            }
        )
        if created:
            self.update_user_info(user, token, user_info["sub"])
        return user, None

    @staticmethod
    def get_jwt_key(token):
        """
        Retrieve the public key from Auth0 for verifying the JWT token.

        This method uses the JWK URL from settings to retrieve the correct public
        key needed for validating the JWT token's signature.

        Args:
            token (str): The JWT token to verify.

        Returns:
            dict: The JWK key used to verify the token's signature.

        Raises:
            NotAuthenticated: If the JWT token is invalid or the signature cannot be verified.
        """
        try:
            return jwt_client.get_signing_key_from_jwt(token)
        except jwt.PyJWTError:
            raise NotAuthenticated({"success": False, "detail": _("Invalid token.")})

    def authenticate_with_auth0(self, token):
        """
        Authenticate the JWT token with Auth0 by verifying and decoding it.

        This method decodes the JWT token using the public key and returns the decoded
        user information if the token is valid. It checks the token's signature and expiration.

        Args:
            token (str): The JWT token to decode and verify.

        Returns:
            dict: A dictionary containing the user information extracted from the token.

        Raises:
            NotAuthenticated: If the JWT token is invalid, expired, or missing required fields.
        """
        jwk_key = self.get_jwt_key(token)
        try:
            return jwt.decode(
                token,
                jwk_key.key,
                algorithms=auth.JWT_AUTH["JWT_ALGORITHM"],
                options={
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_aud": True,
                    "require": ["sub", "exp", "iss"],
                },
                audience=[auth.BACKEND_DOMAIN, auth.AUTH0_DOMAIN]
            )
        except jwt.PyJWTError as err:
            raise NotAuthenticated({"success": False, "detail": str(err)})

    def get_user_info_from_auth0(self, token):
        """
        Retrieve additional user information from Auth0.

        This method sends a request to the Auth0 API to fetch the user's profile data
        based on the `auth0_id` extracted from the JWT token.

        Args:
            token (str): The JWT token to verify.
            auth0_id (str): The unique identifier of the user in Auth0.

        Returns:
            dict: A dictionary containing the user's information from Auth0.

        Raises:
            NotAuthenticated: If there is an issue with the request to Auth0, such as connectivity issues.
        """

        session = requests.Session()
        url = f"https://{auth.AUTH0_DOMAIN}/userinfo"
        headers = {"Authorization": f"Bearer {token}"}
        try:
            response = session.get(url, headers=headers)
            response.raise_for_status()
        except RequestException as err:
            raise NotAuthenticated({"success": False, "detail": str(err)})
        return response.json()

    def update_user_info(self, user, token, auth0_id):
        """
        Update user information in the database by fetching data from Auth0.

        This method updates the user's email, phone, and other personal information in the database.

        Args:
            user (User): The user instance to update.
            token (str): The JWT token used to authenticate the user.
            auth0_id (str): The unique identifier of the user in Auth0.
        """
        personal_user_info = self.get_user_info_from_auth0(token)
        user.email = personal_user_info.get("email")
        user.phone = personal_user_info.get("phone")
        user.save()
