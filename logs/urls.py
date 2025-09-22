from django.urls import path
from django.contrib.auth import views as auth_views
from .views import CustomLoginView
from . import views

app_name = 'logs'

urlpatterns = [
    path('', views.log_list, name='log_list'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='user_signup'),
    path('login/', CustomLoginView.as_view(), name='user_login'),

    # Password reset request form
    path('password_reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),

    # Page shown after requesting reset
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),

    # Link user clicks in email
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),

    # Page shown after password is reset
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
]