from location_api.serializers import LocationSerializer


class CustomLocationSerializer(LocationSerializer):
    class Meta(LocationSerializer.Meta):
        fields = (*LocationSerializer.Meta.fields, "notes", "external_id")
