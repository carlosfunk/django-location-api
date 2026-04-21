from location_api.views import LocationViewSet

from myapp.serializers import CustomLocationSerializer


class CustomLocationViewSet(LocationViewSet):
    serializer_class = CustomLocationSerializer
