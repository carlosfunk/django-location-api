from django.contrib.gis.db import models

from location_api_core.models import AbstractBaseLocation


class CustomLocation(AbstractBaseLocation):
    """A Location with a free-form notes field that isn't on the stock model."""

    notes = models.TextField(blank=True, default="")
    external_id = models.CharField(max_length=64, blank=True, default="", db_index=True)

    # `AbstractBaseLocation.Meta` holds the index on `search_vector`.
    class Meta(AbstractBaseLocation.Meta):
        ordering = ("name",)
