from django.urls import path
from . import api_views
app_name = 'api'

urlpatterns = [
    path('register/', api_views.RegisterAPIView.as_view(), name='register'),
    path('users/', api_views.UserListAPIView.as_view(), name='user_list'),
    path('me/', api_views.AuthUserAPIView.as_view(), name='auth_user'),
]
