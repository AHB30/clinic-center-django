# """
# URL configuration for CureDentalCenter project.
#
# The `urlpatterns` list routes URLs to views. For more information please see:
#     https://docs.djangoproject.com/en/5.2/topics/http/urls/
# Examples:
# Function views
#     1. Add an import:  from my_app import views
#     2. Add a URL to urlpatterns:  path('', views.home, name='home')
# Class-based views
#     1. Add an import:  from other_app.views import Home
#     2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
# Including another URLconf
#     1. Import the include() function: from django.urls import include, path
#     2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
# """
from django.contrib.auth import views as auth_views
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', include(('main.urls', 'main'), namespace='main')),           # Main app (web)
    path('logs/', include(('logs.urls', 'logs'), namespace='logs')),       # Logs app (web)
    path('admin/', admin.site.urls),                                       # Admin site

    path('api/', include(('api.urls', 'api'), namespace='api')),

    # Authentication APIs via Djoser
    path('api/auth/', include('djoser.urls')),
    path('api/auth/', include('djoser.urls.authtoken')),

    path('appointment/', include(('appointment.urls', 'appointment'), namespace='appointment')),  # Appointment web
    path('api/appointment/', include(('appointment.urls', 'appointment_api'), namespace='appointment_api')),  # Appointment API
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)