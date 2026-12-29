from django.contrib.gis.geos import Point
from django.core.management import call_command
from django.test import TestCase

from location_api.models import Location
from tests.factories import LocationFactory


class TestLocation(TestCase):
    def test_location_creation(self):
        """Test Location model creation"""
        location = Location.objects.create(
            name="Test Location",
            point=Point(-38.144275, 176.282217),
            country_code="NZ",
            gisprecision="manual",
        )
        self.assertEqual(str(location), "Test Location")
        self.assertEqual(location.country_code, "NZ")
        self.assertEqual(location.gisprecision, "manual")

    def test_location_inherits_from_abstract_base(self):
        """Test that Location properly inherits from AbstractBaseLocation"""
        from location_api_core.models import AbstractBaseLocation

        location = Location(name="Test Location", point=Point(-122.4194, 37.7749))

        # Should have all AbstractBaseLocation fields
        self.assertTrue(hasattr(location, "supplier"))
        self.assertTrue(hasattr(location, "created"))
        self.assertTrue(hasattr(location, "modified"))
        self.assertTrue(hasattr(location, "slug"))
        self.assertTrue(hasattr(location, "attributes"))
        self.assertTrue(hasattr(location, "archived"))

        # Should be an instance of AbstractBaseLocation
        self.assertIsInstance(location, AbstractBaseLocation)

    def test_location_absolute_url(self):
        """Test get_absolute_url method"""
        location = LocationFactory()
        url = location.get_absolute_url()
        expected_url = f"/api/location/{location.id}/"
        self.assertEqual(url, expected_url)

    def test_location_managers(self):
        """Test that Location has the correct managers"""
        # Should have ActiveManager as default
        self.assertTrue(hasattr(Location, "objects"))
        self.assertTrue(hasattr(Location, "objects_with_archived"))

        # Test manager behavior
        active_location = Location.objects.create(
            name="Active Location", point=Point(-122.4194, 37.7749), archived=False
        )
        Location.objects.create(name="Archived Location", point=Point(-122.4194, 37.7749), archived=True)

        # Default manager should exclude archived
        self.assertEqual(Location.objects.count(), 1)
        self.assertEqual(Location.objects.first(), active_location)

        # objects_with_archived should include all
        self.assertEqual(Location.objects_with_archived.count(), 2)

    def test_location_ordering(self):
        """Test that Location uses correct ordering"""
        Location.objects.create(name="Zebra Location", point=Point(-122.4194, 37.7749))
        Location.objects.create(name="Alpha Location", point=Point(-122.4194, 37.7749))
        Location.objects.create(name="Beta Location", point=Point(-122.4194, 37.7749))

        locations = list(Location.objects.all())
        names = [loc.name for loc in locations]

        self.assertEqual(names, ["Alpha Location", "Beta Location", "Zebra Location"])


class TestMigrations(TestCase):
    def test_models_have_no_missing_migration(self):
        # `makemigrations --check` raises `SystemExit` when a model differs from the migrations.
        call_command("makemigrations", "--check", "--dry-run", verbosity=0)
