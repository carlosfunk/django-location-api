from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from tests.factories import LocationFactory, SupplierFactory


class LocationAPITests(APITestCase):
    def setUp(self):
        supplier = SupplierFactory()
        self.location = LocationFactory(supplier=supplier)

    def test_location_detail(self):
        """
        Ensure we can get a location.
        """
        url = reverse("location-detail", kwargs={"pk": self.location.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_location_list(self):
        """Test location list endpoint"""
        url = reverse("location-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotEqual(response.data["features"], [])

    def test_location_bbox_search(self):
        """Test bounding box search functionality"""
        url = reverse("location-list") + "?in_gbbox=-37.802284,175.213435,-37.765111,175.351365"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotEqual(response.data["features"], [])
        for feature in response.data["features"]:
            self.assertEqual(feature["id"], self.location.id)

    def test_location_create(self):
        """Test creating a new location via API"""
        url = reverse("location-list")
        data = {
            "name": "New Test Location",
            "point": {
                "type": "Point",
                "coordinates": [175.2801599999999951, -37.7911080000000013],
            },
            "country_code": "NZ",
            "gisprecision": "manual",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["properties"]["name"], "New Test Location")

    def test_location_update(self):
        """Test updating a location via API"""
        url = reverse("location-detail", kwargs={"pk": self.location.id})
        data = {
            "name": "Updated Location Name",
            "point": {
                "type": "Point",
                "coordinates": [175.2801599999999951, -37.7911080000000013],
            },
            "country_code": "NZ",
        }
        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["properties"]["name"], "Updated Location Name")

    def test_location_delete(self):
        """Test deleting a location via API"""
        url = reverse("location-detail", kwargs={"pk": self.location.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)


class LocationSearchAPITests(APITestCase):
    def setUp(self):
        supplier = SupplierFactory()
        self.location = LocationFactory(supplier=supplier)

    def test_search_get(self):
        """Test search endpoint with term parameter"""
        url = reverse("search") + f"?term={self.location.name}"
        resp = self.client.get(url)

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(
            resp.data,
            [
                {
                    "value": f"{self.location.id}-{self.location.slug}",
                    "label": self.location.name,
                }
            ],
        )

    def test_search_post_not_allowed(self):
        """Test that POST is not allowed on search endpoint"""
        url = reverse("search")
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, 405)

    def test_search_bad_request_no_term(self):
        """Test search endpoint without term parameter returns 400"""
        url = reverse("search")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(resp.data["detail"], "No search term provided")

    def test_search_multiple_terms(self):
        """Test search with multiple terms"""
        supplier = SupplierFactory(name="TestSupplier")
        LocationFactory(name="Central Park", supplier=supplier)

        # Search for both terms
        url = reverse("search") + "?term=Central TestSupplier"
        resp = self.client.get(url)

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["label"], "Central Park")

    def test_search_no_results(self):
        """Test search that returns no results"""
        url = reverse("search") + "?term=NonexistentLocation"
        resp = self.client.get(url)

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data, [])

    def test_search_matches_attribute_string_value(self):
        """Values stored in attributes JSON are full-text searchable."""
        target = LocationFactory(
            name="Aardvark Station",
            attributes={"operator": "Tesla Supercharger"},
        )
        url = reverse("search") + "?term=tesla"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        labels = [row["label"] for row in resp.data]
        self.assertIn(target.name, labels)

    def test_search_matches_nested_attribute_value(self):
        """Nested string values inside attributes JSON are searchable."""
        target = LocationFactory(
            name="Some Charger",
            attributes={"address": {"street": "42 Lambton Quay"}},
        )
        url = reverse("search") + "?term=lambton"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        labels = [row["label"] for row in resp.data]
        self.assertIn(target.name, labels)

    def test_search_does_not_match_attribute_keys(self):
        """JSON keys themselves are not indexed, so searching for a word
        that only appears as a key name (e.g. 'operator') must not return
        the Location unless that word is also a *value* somewhere."""
        LocationFactory(
            name="Keyword Only In Keys",
            attributes={"operator": "NorthPole"},
        )
        url = reverse("search") + "?term=operator"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        labels = [row["label"] for row in resp.data]
        self.assertNotIn("Keyword Only In Keys", labels)

    def test_search_vector_updates_on_attribute_change(self):
        """Editing attributes should re-populate search_vector via trigger."""
        loc = LocationFactory(
            name="Mutable Spot",
            attributes={"operator": "OldCo"},
        )

        resp = self.client.get(reverse("search") + "?term=oldco")
        self.assertIn(loc.name, [r["label"] for r in resp.data])

        loc.attributes = {"operator": "NewCo"}
        loc.save()

        resp = self.client.get(reverse("search") + "?term=oldco")
        self.assertNotIn(loc.name, [r["label"] for r in resp.data])

        resp = self.client.get(reverse("search") + "?term=newco")
        self.assertIn(loc.name, [r["label"] for r in resp.data])
