from django.contrib.gis.geos import Point
from django.db import connection
from django.test import TestCase

from location_api.models import Location
from location_api_core.signals import install_search_triggers

TABLE = connection.ops.quote_name(Location._meta.db_table)


class TestInstallSearchTriggers(TestCase):
    def test_backfills_null_search_vectors(self):
        location = Location.objects.create(name="Alpha", point=Point(174.7, -36.8), attributes={"tags": "zulu"})
        # The update trigger fires only on name/attributes, so this leaves NULL rows
        # like a table that received the column in a migration.
        Location.objects.update(search_vector=None)

        install_search_triggers(sender=None)

        location.refresh_from_db()
        self.assertEqual(location.search_vector, "'alpha':1A 'zulu':2B")
        self.assertFalse(Location.objects.filter(search_vector__isnull=True).exists())

    def test_removes_triggers_from_table_without_search_vector_column(self):
        # State after a consumer reverses the migration that added the column.
        with connection.cursor() as cur:
            cur.execute(f"ALTER TABLE {TABLE} DROP COLUMN search_vector;")

            install_search_triggers(sender=None)

            cur.execute(
                "SELECT count(*) FROM pg_trigger WHERE tgrelid = to_regclass(%s) AND tgname LIKE %s;",
                [TABLE, "%search_vector%"],
            )
            self.assertEqual(cur.fetchone()[0], 0)
            # A trigger left on the table fails here: record "new" has no field "search_vector".
            cur.execute(
                f"INSERT INTO {TABLE} (created, modified, name, slug, point, country_code, gisprecision, archived) "
                "VALUES (now(), now(), 'Raw', 'raw', ST_SetSRID(ST_MakePoint(174.7, -36.8), 4326), '', '', false);"
            )

    def test_skips_table_that_does_not_exist(self):
        # State before a consumer applies its first migration.
        with connection.cursor() as cur:
            cur.execute(f"DROP TABLE {TABLE} CASCADE;")

        install_search_triggers(sender=None)
