from django.apps import AppConfig


class UsersConfig(AppConfig):
    """
    Configuration class for the Users app.

    This class is responsible for setting up configurations related to the 'users' 
    app in the Django project. It is inherited from Django's `AppConfig` and allows
    customization of app behaviors, such as default auto field type and app name.

    Attributes:
        default_auto_field (str): Specifies the default field type for automatically 
                                   generated primary keys (in this case, BigAutoField).
        name (str): The full Python path to the application. In this case, it is 'api.v1.users',
                   which specifies the app's location within the project directory structure.
    """
    
    default_auto_field = "django.db.models.BigAutoField"
    name = "api.v1.users"
