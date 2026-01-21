from django.urls import path
from api.v1.users.views.user_views import UserUpdateView, UserView


urlpatterns = [
    path('update/', UserUpdateView.as_view(), name='user-update'),
    path('me/', UserView.as_view(), name='get-corrent-user'),
]