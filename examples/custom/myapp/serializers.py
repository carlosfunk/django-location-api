from rest_framework_gis.serializers import GeoFeatureModelSerializer

from myapp.models import CustomLocation


class CustomLocationSerializer(GeoFeatureModelSerializer):
    class Meta:
        model = CustomLocation
        geo_field = "point"
        fields = (
            "id",
            "name",
            "slug",
            "supplier",
            "attributes",
            "archived",
            "notes",
            "external_id",
        )
