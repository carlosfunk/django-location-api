from django.contrib.gis.geos import Point
from django.test import TestCase

from location_api_core.models import Supplier, SupplierAlias, AbstractBaseLocation


class TestSupplier(TestCase):
    def test_supplier_creation(self):
        supplier = Supplier.objects.create(name="Test Supplier")
        self.assertEqual(str(supplier), "Test Supplier")

    def test_supplier_identify_exact_match(self):
        supplier = Supplier.objects.create(name="Acme Corp")
        identified = Supplier.objects.identify("Acme Corp")
        self.assertEqual(identified, supplier)

    def test_supplier_identify_case_insensitive(self):
        supplier = Supplier.objects.create(name="Acme Corp")
        identified = Supplier.objects.identify("acme corp")
        self.assertEqual(identified, supplier)

    def test_supplier_identify_partial_match(self):
        supplier = Supplier.objects.create(name="Acme")
        identified = Supplier.objects.identify("Acme Corporation Limited")
        self.assertEqual(identified, supplier)

    def test_supplier_identify_with_alias(self):
        supplier = Supplier.objects.create(name="Tesla")
        SupplierAlias.objects.create(regex=r"Tesla.*Supercharger", supplier=supplier)
        identified = Supplier.objects.identify("Tesla Supercharger Network")
        self.assertEqual(identified, supplier)

    def test_supplier_identify_no_match(self):
        Supplier.objects.create(name="Tesla")
        identified = Supplier.objects.identify("ChargePoint")
        self.assertIsNone(identified)


class TestSupplierAlias(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(name="Tesla")

    def test_supplier_alias_creation(self):
        alias = SupplierAlias.objects.create(
            regex=r"Tesla.*Supercharger", supplier=self.supplier
        )
        self.assertEqual(str(alias), "Tesla.*Supercharger")
        self.assertEqual(alias.supplier, self.supplier)


class TestAbstractBaseLocation(TestCase):
    def test_abstract_location_fields(self):
        """Test that AbstractBaseLocation has all expected fields"""
        supplier = Supplier.objects.create(name="Test Supplier")

        # Test we can create an instance using the concrete Location model
        from location_api.models import Location

        location = Location(
            name="Test Location",
            point=Point(-122.4194, 37.7749),
            country_code="US",
            supplier=supplier,
            attributes={"type": "test"},
        )
        location.save()

        # Verify it's an instance of AbstractBaseLocation
        self.assertIsInstance(location, AbstractBaseLocation)

        # Test fields
        self.assertEqual(location.name, "Test Location")
        self.assertEqual(location.country_code, "US")
        self.assertEqual(location.supplier, supplier)
        self.assertFalse(location.archived)
        self.assertEqual(location.attributes, {"type": "test"})

        # Test that all AbstractBaseLocation fields are accessible
        self.assertTrue(hasattr(location, "supplier"))
        self.assertTrue(hasattr(location, "created"))
        self.assertTrue(hasattr(location, "modified"))
        self.assertTrue(hasattr(location, "slug"))
        self.assertTrue(hasattr(location, "attributes"))
        self.assertTrue(hasattr(location, "archived"))

    def test_slug_generation(self):
        """Test that slug is generated correctly"""
        supplier = Supplier.objects.create(name="Test Supplier")
        from location_api.models import Location

        location = Location(
            name="Test Location Name",
            point=Point(-122.4194, 37.7749),
            supplier=supplier,
        )
        location.save()

        # Should generate slug from name and supplier
        self.assertEqual(location.slug, "test-location-name-test-supplier")

    def test_archive_method(self):
        """Test the archive method"""
        from location_api.models import Location

        location = Location.objects.create(
            name="Test Location", point=Point(-122.4194, 37.7749)
        )

        self.assertFalse(location.archived)
        location.archive()
        self.assertTrue(location.archived)


class TestActiveManager(TestCase):
    def setUp(self):
        from location_api.models import Location

        self.active_location = Location.objects.create(
            name="Active Location", point=Point(-122.4194, 37.7749), archived=False
        )
        self.archived_location = Location.objects.create(
            name="Archived Location", point=Point(-122.4194, 37.7749), archived=True
        )

    def test_active_manager_excludes_archived(self):
        """Test that default manager excludes archived items"""
        from location_api.models import Location

        # Default manager should exclude archived
        active_count = Location.objects.count()
        self.assertEqual(active_count, 1)

        # objects_with_archived should include all
        all_count = Location.objects_with_archived.count()
        self.assertEqual(all_count, 2)
