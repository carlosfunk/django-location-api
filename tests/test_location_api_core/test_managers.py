from django.contrib.gis.geos import Point
from django.test import TestCase

from location_api_core.models import Supplier, SupplierAlias


class TestSupplierManager(TestCase):
    def setUp(self):
        self.supplier1 = Supplier.objects.create(name="Tesla Motors")
        self.supplier2 = Supplier.objects.create(name="ChargePoint")

        # Create aliases
        SupplierAlias.objects.create(regex=r"Tesla.*Supercharger", supplier=self.supplier1)
        SupplierAlias.objects.create(regex=r"Supercharger.*Network", supplier=self.supplier1)
        SupplierAlias.objects.create(regex=r"CP\d+", supplier=self.supplier2)

    def test_identify_exact_name_match(self):
        """Test exact supplier name matching"""
        result = Supplier.objects.identify("Tesla Motors")
        self.assertEqual(result, self.supplier1)

    def test_identify_case_insensitive_name_match(self):
        """Test case insensitive name matching"""
        result = Supplier.objects.identify("tesla motors")
        self.assertEqual(result, self.supplier1)

    def test_identify_partial_name_match(self):
        """Test partial name matching in a longer string"""
        result = Supplier.objects.identify("Tesla Motors Inc.")
        self.assertEqual(result, self.supplier1)

    def test_identify_with_alias_regex(self):
        """Test identification using supplier alias regex"""
        result = Supplier.objects.identify("Tesla Supercharger Station")
        self.assertEqual(result, self.supplier1)

        result = Supplier.objects.identify("Supercharger Network Location")
        self.assertEqual(result, self.supplier1)

        result = Supplier.objects.identify("Station CP1234")
        self.assertEqual(result, self.supplier2)

    def test_identify_priority_name_over_alias(self):
        """Test that exact name match takes priority over alias match"""
        # Create a supplier whose name might match another's alias
        supplier3 = Supplier.objects.create(name="Supercharger")

        result = Supplier.objects.identify("Supercharger")
        # Should match the supplier named "Supercharger", not Tesla via alias
        self.assertEqual(result, supplier3)

    def test_identify_no_match(self):
        """Test when no supplier matches"""
        result = Supplier.objects.identify("Unknown Network")
        self.assertIsNone(result)

    def test_identify_empty_string(self):
        """Test identification with empty string"""
        result = Supplier.objects.identify("")
        self.assertIsNone(result)

    def test_identify_multiple_alias_matches(self):
        """Test when multiple aliases could match - should return first supplier found"""
        # Create overlapping aliases
        supplier3 = Supplier.objects.create(name="Generic")
        SupplierAlias.objects.create(regex=r"Tesla", supplier=supplier3)

        result = Supplier.objects.identify("Tesla Supercharger")
        # Should match one of the suppliers, behavior may depend on query order
        self.assertIn(result, [self.supplier1, supplier3])

    def test_identify_name_with_unbalanced_parenthesis(self):
        """A supplier name is plain text, so `(` is not a bad pattern"""
        Supplier.objects.create(name="(")

        result = Supplier.objects.identify("Tesla Motors")
        self.assertEqual(result, self.supplier1)

    def test_identify_name_dot_is_literal(self):
        """A supplier named `.` matches only a string that contains a dot"""
        dot = Supplier.objects.create(name=".")

        self.assertIsNone(Supplier.objects.identify("Shell"))
        self.assertEqual(Supplier.objects.identify("Shell Ltd."), dot)

    def test_identify_name_with_regex_characters(self):
        """A name with regex characters matches the same literal text"""
        z_energy = Supplier.objects.create(name="Z Energy (NZ)")
        cpp_fuel = Supplier.objects.create(name="C++ Fuel")

        self.assertEqual(Supplier.objects.identify("Z Energy (NZ)"), z_energy)
        self.assertEqual(Supplier.objects.identify("z energy (nz) Taupo"), z_energy)
        self.assertEqual(Supplier.objects.identify("C++ Fuel Hamilton"), cpp_fuel)
        self.assertIsNone(Supplier.objects.identify("Z Energy NZ"))
        self.assertIsNone(Supplier.objects.identify("C Fuel"))

    def test_identify_skips_bad_alias_pattern(self):
        """An alias that is not a valid pattern does not stop the search"""
        SupplierAlias.objects.create(regex="(", supplier=self.supplier2)

        self.assertEqual(Supplier.objects.identify("Station CP1234"), self.supplier2)
        self.assertIsNone(Supplier.objects.identify("Unknown Network"))


class TestActiveManager(TestCase):
    def setUp(self):
        from location_api.models import Location

        # Create active locations
        self.active1 = Location.objects.create(
            name="Active Location 1", point=Point(-122.4194, 37.7749), archived=False
        )
        self.active2 = Location.objects.create(
            name="Active Location 2", point=Point(-122.4194, 37.7749), archived=False
        )

        # Create archived locations
        self.archived1 = Location.objects.create(
            name="Archived Location 1", point=Point(-122.4194, 37.7749), archived=True
        )
        self.archived2 = Location.objects.create(
            name="Archived Location 2", point=Point(-122.4194, 37.7749), archived=True
        )

    def test_default_manager_filters_archived(self):
        """Test that the default objects manager filters out archived items"""
        from location_api.models import Location

        active_locations = list(Location.objects.all())
        self.assertEqual(len(active_locations), 2)
        self.assertIn(self.active1, active_locations)
        self.assertIn(self.active2, active_locations)
        self.assertNotIn(self.archived1, active_locations)
        self.assertNotIn(self.archived2, active_locations)

    def test_objects_with_archived_includes_all(self):
        """Test that objects_with_archived manager includes all items"""
        from location_api.models import Location

        all_locations = list(Location.objects_with_archived.all())
        self.assertEqual(len(all_locations), 4)
        self.assertIn(self.active1, all_locations)
        self.assertIn(self.active2, all_locations)
        self.assertIn(self.archived1, all_locations)
        self.assertIn(self.archived2, all_locations)

    def test_active_manager_queryset_methods(self):
        """Test that ActiveManager supports standard queryset methods"""
        from location_api.models import Location

        # Test filter
        filtered = Location.objects.filter(name__contains="Active")
        self.assertEqual(filtered.count(), 2)

        # Test get
        location = Location.objects.get(name="Active Location 1")
        self.assertEqual(location, self.active1)

        # Test exclude
        excluded = Location.objects.exclude(name="Active Location 1")
        self.assertEqual(excluded.count(), 1)
        self.assertEqual(excluded.first(), self.active2)
