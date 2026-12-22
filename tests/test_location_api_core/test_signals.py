from django.contrib.gis.geos import Point
from django.db import connection
from django.test import TestCase

from location_api.models import Location
from location_api_core.signals import install_search_triggers


class TestInstallSearchTriggers(TestCase):
    def test_backfills_null_search_vectors(self):
        Location.objects.create(name="Backfill Me", point=Point(174.7, -36.8), attributes={"tags": "fuel"})
        # The update trigger fires only on name/attributes, so this leaves NULL rows
        # like a table that received the column in a migration.
        Location.objects.update(search_vector=None)

        install_search_triggers(sender=None)

        self.assertFalse(Location.objects.filter(search_vector__isnull=True).exists())

    def test_skips_table_without_search_vector_column(self):
        # State after a consumer reverses the migration that added the column.
        with connection.cursor() as cur:
            cur.execute(f"ALTER TABLE {Location._meta.db_table} DROP COLUMN search_vector;")

        install_search_triggers(sender=None)
