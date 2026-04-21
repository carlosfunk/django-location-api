from django.contrib.gis import admin

from myapp.models import CustomLocation


@admin.register(CustomLocation)
class CustomLocationAdmin(admin.GISModelAdmin):
    list_display = ("name", "supplier", "external_id", "archived")
    list_filter = ("archived", "supplier")
    search_fields = ("name", "external_id", "notes")
