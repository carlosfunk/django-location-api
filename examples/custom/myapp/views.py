from rest_framework import viewsets

from myapp.models import CustomLocation
from myapp.serializers import CustomLocationSerializer


class CustomLocationViewSet(viewsets.ModelViewSet):
    queryset = CustomLocation.objects.all()
    serializer_class = CustomLocationSerializer
