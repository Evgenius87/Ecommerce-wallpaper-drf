import os

# Auth0 settings
AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
BACKEND_DOMAIN = os.getenv("BACKEND_DOMAIN")

JWT_AUTH = {
    "JWT_ALGORITHM": "RS256",
    "JWT_ISSUER": f"https://{AUTH0_DOMAIN}/",
    "JWK_URL": f"https://{AUTH0_DOMAIN}/.well-known/jwks.json",
}

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "django.contrib.auth.backends.RemoteUserBackend",
]

# Password validation
# https://docs.djangoproject.com/en/4.2/ref/settings/#auth-password-validators
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

AUTH_USER_MODEL = "users.User"
