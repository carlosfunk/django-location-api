=====
Usage
=====

Basic Setup
-----------

1. Add the django-location-api apps to your ``INSTALLED_APPS`` (see Installation for options)

2. Include the location_api URL conf in your project ``urls.py``::

    from django.urls import path, include

    urlpatterns = [
        # ... other patterns
        path("api/", include("location_api.urls")),
        path("", include("location_api.urls.search")),
    ]

3. Run migrations to create the database tables::

    python manage.py migrate

4. (Optional) Configure custom Location model in ``settings.py``::

    LOCATION_API_LOCATION_MODEL = "your_app.Location"

Using Abstract Models
---------------------

When using abstract models, create your custom Location model:

.. code-block:: python

    # myapp/models.py
    from location_api_core.models import AbstractBaseLocation

    class Location(AbstractBaseLocation):
        # Add custom fields
        website = models.URLField(blank=True)
        rating = models.FloatField(null=True, blank=True)
        
        def __str__(self):
            return f"{self.name} ({self.country_code})"
        
        class Meta:
            ordering = ("name",)
            verbose_name_plural = "My Locations"

Register your model in admin:

.. code-block:: python

    # myapp/admin.py
    from django.contrib import admin
    from .models import Location

    @admin.register(Location)
    class LocationAdmin(admin.ModelAdmin):
        list_display = ("name", "country_code", "supplier", "created")
        list_filter = ("country_code", "supplier", "archived")
        search_fields = ("name",)

API Usage
---------

Creating Locations
~~~~~~~~~~~~~~~~~~

.. code-block:: python

    import requests
    from django.contrib.gis.geos import Point

    # Create a location via API
    data = {
        "name": "Central Park",
        "point": {
            "type": "Point", 
            "coordinates": [-73.965355, 40.782865]
        },
        "country_code": "US",
        "attributes": {
            "type": "park",
            "area": "843 acres"
        }
    }
    
    response = requests.post(
        "http://localhost:8000/api/locations/",
        json=data
    )

Querying Locations
~~~~~~~~~~~~~~~~~~

.. code-block:: python

    # List all locations
    response = requests.get("http://localhost:8000/api/locations/")
    
    # Search by name
    response = requests.get(
        "http://localhost:8000/locations/search/?term=park"
    )
    
    # Geographic bounding box query
    # Format: min_lon,min_lat,max_lon,max_lat
    response = requests.get(
        "http://localhost:8000/api/locations/?in_bbox=-74.0,40.7,-73.9,40.8"
    )

Working with Suppliers
~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

    from location_api_core.models import Supplier, SupplierAlias

    # Create supplier
    supplier = Supplier.objects.create(name="My Company")
    
    # Add alias for automatic identification
    SupplierAlias.objects.create(
        supplier=supplier,
        regex=r"my.?company"  # Matches "My Company", "MyCompany", etc.
    )
    
    # Use identify method
    found_supplier = Supplier.objects.identify("MyCompany Ltd")

Model Customization
-------------------

AbstractBaseLocation provides these fields:

* ``name`` - Location name (CharField)
* ``slug`` - Auto-generated slug (SlugField) 
* ``point`` - Geographic coordinates (PointField)
* ``country_code`` - ISO country code (CharField)
* ``gisprecision`` - Precision indicator (CharField)
* ``supplier`` - Foreign key to Supplier (ForeignKey)
* ``created`` - Creation timestamp (DateTimeField)
* ``modified`` - Last modified timestamp (DateTimeField)
* ``attributes`` - Additional JSON data (JSONField)
* ``archived`` - Soft delete flag (BooleanField)

You can override any of these fields or add new ones:

.. code-block:: python

    class Location(AbstractBaseLocation):
        # Override supplier relationship
        supplier = models.ForeignKey(
            'myapp.MySupplier',
            on_delete=models.CASCADE,
            related_name='locations'
        )
        
        # Add custom fields
        phone = models.CharField(max_length=20, blank=True)
        email = models.EmailField(blank=True)
        
        # Override methods
        def get_absolute_url(self):
            return f"/locations/{self.slug}/"

Admin Interface
---------------

Start the development server and visit the Django admin at http://127.0.0.1:8000/admin/ to:

* Create and manage locations
* Set up suppliers and their aliases
* View location data on maps (if django-leaflet is installed)
* Bulk import/export location data