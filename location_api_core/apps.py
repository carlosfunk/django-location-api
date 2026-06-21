from django.apps import AppConfig
from django.db.models.signals import post_migrate


class LocationApiCoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "location_api_core"

    def ready(self):
        from .signals import install_search_triggers

        post_migrate.connect(install_search_triggers, sender=self)
