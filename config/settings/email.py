import os


# Email settings
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.getenv("EMAIL_HOST")
EMAIL_PORT = os.getenv("EMAIL_PORT")
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS") == "True"
EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL") == "True"

# SendPulse settings
CLIENT_ID = os.getenv("SEND_PULSE_ID")
CLIENT_SECRET = os.getenv("SEND_PULSE_SECRET")
ADRESSBOOK_ID = os.getenv("ADRESSBOOK_ID")
