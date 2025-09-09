"""
URL configuration for config project.
The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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

from django.http import HttpResponse
from django.urls import path
from ninja import NinjaAPI

from youtube.api import router as youtube_router

api = NinjaAPI()


def safe_add_router(api, path, router):
    if not any(registered_path == path for registered_path, _ in api._routers):
        api.add_router(path, router)


safe_add_router(api, "/youtube", youtube_router)


def home_view(request):
    return HttpResponse(status=200)


urlpatterns = [
    path("", home_view),
    path("api/v1/", api.urls),
]
