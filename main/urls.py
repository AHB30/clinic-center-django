from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'main'

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Dashboards
    path('dashboard/user/', views.user_dashboard, name='user_dashboard'),  # normal user dashboard
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),  # admin/staff dashboard

    # Appointment Booking & Listing
    path('appointments/', views.appointment_list_view, name='appointment_list'),  # optional list page
    path('appointments/book/', views.book_appointment, name='book_appointment'),

    # Auth routes (login/logout)
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='main:home'), name='logout'),
    path('signup/', auth_views.LoginView.as_view(template_name='registration/signup.html'), name='signup'),
]
