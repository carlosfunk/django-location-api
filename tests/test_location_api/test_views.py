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
        url = (
            reverse("location-list")
            + "?in_gbbox=-37.802284,175.213435,-37.765111,175.351365"
        )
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
        location = LocationFactory(name="Central Park", supplier=supplier)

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
