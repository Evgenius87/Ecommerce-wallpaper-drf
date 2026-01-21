from django.apps import AppConfig


class TexturesConfig(AppConfig):
    """
    Configuration class for the 'Textures' application in the 'api.v1' module.

    This class is used to define the configuration for the 'textures' app, including
    setting the default auto field type and the app's name within the project.

    Attributes:
        default_auto_field (str): Specifies the default field type for auto-generated primary keys
            in models within the app. In this case, it is set to 'BigAutoField' to use a 64-bit integer.
        name (str): The full Python path to the application, which in this case is 'api.v1.textures'.
    """
    
    default_auto_field = "django.db.models.BigAutoField"
    name = "api.v1.textures"
