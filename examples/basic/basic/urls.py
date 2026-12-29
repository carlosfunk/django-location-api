"""URL configuration for the basic example project."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # The search route must come first. In the other order, the detail route
    # `/api/location/{id}/` matches `/api/location/search/`.
    path("api/location/", include("location_api.urls.search")),
    path("api/", include("location_api.urls")),
]
