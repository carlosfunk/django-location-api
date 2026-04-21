"""URL configuration for the custom example project."""

from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from myapp.views import CustomLocationViewSet

router = DefaultRouter()
router.register(r"location", CustomLocationViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
]
