"""URL configuration for the custom example project."""

from django.contrib import admin
from django.urls import include, path

from myapp.views import CustomLocationViewSet

from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r"location", CustomLocationViewSet, basename="location")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
]
