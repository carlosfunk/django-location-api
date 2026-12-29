=====
Usage
=====

Basic Setup
-----------

1. Add the ``django-location-api`` apps to ``INSTALLED_APPS``. The
   Installation page gives the options.

2. Include the ``location_api`` URLconfs in the ``urls.py`` of your project::

    from django.urls import path, include

    urlpatterns = [
        # ... other patterns
        path("api/", include("location_api.urls")),
        path("", include("location_api.urls.search")),
    ]

3. Run ``migrate`` to create the database tables::

    python manage.py migrate

4. Optional: set a custom Location model in ``settings.py``::

    LOCATION_API_LOCATION_MODEL = "your_app.Location"

Using Abstract Models
---------------------

With the abstract models, define your custom Location model:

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

Register your model in the Django admin:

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

Models
------

``AbstractBaseLocation``
    * ``name`` - the location name, at most 255 characters
    * ``point`` - a PostGIS point
    * ``country_code`` - at most 3 characters, optional
    * ``gisprecision`` - free text, optional
    * ``attributes`` - a JSON field for other data
    * ``supplier`` - an optional foreign key to ``Supplier``
    * ``slug`` - written on ``save()`` from the name and the supplier name
    * ``archived`` - when true, ``objects`` and the API hide the row.
      ``objects_with_archived`` includes archived rows.
    * ``search_vector`` - the full-text search vector, written by database
      triggers
    * ``created`` and ``modified`` - timestamps

``Supplier``
    A supplier is the brand or the operator of a location, for example a fuel
    brand or a charging network.

    * ``name`` - the supplier name, unique
    * ``Supplier.objects.identify(string)`` is a manager method. It returns the
      first supplier whose name or alias matches the string as a regular
      expression, without regard to case. It returns ``None`` when no supplier
      matches.

``SupplierAlias``
    * ``regex`` - a regular expression that identifies the supplier
    * ``supplier`` - a foreign key to ``Supplier``

Full-text search
----------------

Since version 0.3.0, ``AbstractBaseLocation`` has PostgreSQL full-text search.

* ``search_vector`` is a ``SearchVectorField`` column with a GIN index.
* The vector holds ``name`` with weight A. It holds the string values and the
  numeric values of ``attributes`` with weight B.
* ``location_api_core`` connects a ``post_migrate`` handler. On each
  ``migrate``, the handler installs an INSERT trigger and an UPDATE trigger on
  the table of each concrete ``AbstractBaseLocation`` subclass. The triggers
  write ``search_vector`` when ``name`` or ``attributes`` changes.
* The handler also fills ``search_vector`` for existing rows where it is NULL.

``location_api`` includes the migration for the column and the index. If you
use your own Location model, run ``makemigrations`` and then ``migrate`` after
an upgrade from a version before 0.3.0 to add the column and the index to your
table.

Model Customization
-------------------

The `Models`_ section lists the fields of ``AbstractBaseLocation``.

You can override these fields or add fields:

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

Start the development server and open the Django admin at http://127.0.0.1:8000/admin/ to:

* Create and manage locations
* Set up suppliers and their aliases
* View location data on maps (if django-leaflet is installed)
* Bulk import/export location data