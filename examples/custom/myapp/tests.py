from django.contrib.auth.models import User
from rest_framework.test import APITestCase

FEATURE = {
    "type": "Feature",
    "geometry": {"type": "Point", "coordinates": [-73.965, 40.782]},
    "properties": {"name": "Central Park", "notes": "iconic NYC park", "external_id": "cp-001"},
}


class CustomLocationApiTests(APITestCase):
    def test_write_then_read(self):
        # A write has a user, so the test also passes when the view refuses anonymous writes.
        self.client.force_authenticate(User.objects.create_user("editor"))
        created = self.client.post("/api/location/", FEATURE, format="json")
        self.assertEqual(created.status_code, 201, created.content)
        self.client.force_authenticate(None)

        listed = self.client.get("/api/location/")
        self.assertEqual(len(listed.json()["features"]), 1)

        detail = self.client.get(f"/api/location/{created.json()['id']}/")
        self.assertEqual(detail.json()["properties"]["external_id"], "cp-001")

        found = self.client.get("/api/location/search/", {"term": "central"})
        self.assertEqual([row["label"] for row in found.json()], ["Central Park"])
