from django.conf import settings
from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer


def get_location_model():
    """Get the Location model to use for serialization"""
    from django.apps import apps

    # Allow override via settings
    model_path = getattr(settings, "LOCATION_API_LOCATION_MODEL", "location_api.Location")
    app_label, model_name = model_path.split(".")
    return apps.get_model(app_label, model_name)


class LocationSerializer(serializers.HyperlinkedModelSerializer, GeoFeatureModelSerializer):
    supplier = serializers.StringRelatedField()

    # The DRF stubs declare `Meta` as a nested class. `ty` rejects each override of it.
    class Meta:  # ty: ignore[incompatible-attribute-override]
        model = get_location_model()
        geo_field = "point"
        fields = (
            "id",
            "country_code",
            "gisprecision",
            "url",
            "name",
            "supplier",
            "attributes",
        )
