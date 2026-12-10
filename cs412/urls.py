"""
URL configuration for cs412 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # Added path to quotes application
    path('cs412/quotes/', include("quotes.urls")),
    # Added path to restaurant application
    path('cs412/restaurant/', include("restaurant.urls")),
    # Added path to mini_instagram application
    path('cs412/mini_insta/', include("mini_insta.urls")),
    # Added path to voter_analytics
    path('cs412/voter_analytics/', include("voter_analytics.urls")),
    # Added path to dadjokes
    path('cs412/dadjokes/', include("dadjokes.urls")),
    # Added path to Final Project
    path('cs412/project/', include("project.urls")),
]
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


