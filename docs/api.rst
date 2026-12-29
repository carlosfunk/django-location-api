===
API
===

Django Location API provides REST API endpoints for managing locations and suppliers.

Authentication
--------------

The API uses Django's default authentication. In production, add one of these:

* Token authentication
* Session authentication  
* API key authentication

Endpoints Overview
------------------

Base URL: ``/api/``

* ``GET /api/locations/`` - List locations
* ``POST /api/locations/`` - Create location
* ``GET /api/locations/{id}/`` - Retrieve location
* ``PUT /api/locations/{id}/`` - Update location
* ``PATCH /api/locations/{id}/`` - Partial update location  
* ``DELETE /api/locations/{id}/`` - Delete location

Search URL: ``/locations/search/``

* ``GET /locations/search/?term={query}`` - Search locations by name or supplier

Location Endpoints
------------------

List Locations
~~~~~~~~~~~~~~

``GET /api/locations/``

Query parameters:

* ``in_bbox`` - Geographic bounding box filter (min_lon,min_lat,max_lon,max_lat)
* ``in_gbbox`` - Google-style bounding box filter (lat_lo,lng_lo,lat_hi,lng_hi)
* ``page`` - Page number for pagination
* ``page_size`` - Number of results per page

Example response:

.. code-block:: json

    {
        "type": "FeatureCollection",
        "features": [
            {
                "id": 1,
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [-73.965355, 40.782865]
                },
                "properties": {
                    "name": "Central Park",
                    "country_code": "US",
                    "gisprecision": "manual",
                    "supplier": "NYC Parks",
                    "attributes": {
                        "type": "park",
                        "area": "843 acres"
                    },
                    "url": "http://localhost:8000/api/locations/1/"
                }
            }
        ]
    }

Create Location
~~~~~~~~~~~~~~~

``POST /api/locations/``

Request body:

.. code-block:: json

    {
        "name": "Central Park", 
        "point": {
            "type": "Point",
            "coordinates": [-73.965355, 40.782865]
        },
        "country_code": "US",
        "supplier": 1,
        "attributes": {
            "type": "park",
            "area": "843 acres" 
        }
    }

Required fields:

* ``name`` - Location name
* ``point`` - GeoJSON Point geometry

Optional fields:

* ``country_code`` - ISO country code
* ``gisprecision`` - Precision indicator
* ``supplier`` - Supplier ID
* ``attributes`` - Additional JSON data

Retrieve Location
~~~~~~~~~~~~~~~~~

``GET /api/locations/{id}/``

The response is one location in GeoJSON format.

Update Location
~~~~~~~~~~~~~~~

``PUT /api/locations/{id}/`` - Full update
``PATCH /api/locations/{id}/`` - Partial update

The request format is the same as for create. For PATCH, all fields are optional.

Delete Location
~~~~~~~~~~~~~~~

``DELETE /api/locations/{id}/``

The response is 204 No Content on success.

Search Endpoint
---------------

Location Search
~~~~~~~~~~~~~~~

``GET /locations/search/?term={query}``

The endpoint searches locations by name and supplier name. It returns results for an autocomplete widget.

Query parameters:

* ``term`` - Search query (required)

Example response:

.. code-block:: json

    [
        {
            "label": "Central Park",
            "value": "1-central-park"
        },
        {
            "label": "Bryant Park", 
            "value": "2-bryant-park"
        }
    ]

Geographic Filtering
--------------------

Bounding Box Filter
~~~~~~~~~~~~~~~~~~~

Filter locations within a geographic bounding box:

.. code-block:: bash

    # Standard format: min_lon,min_lat,max_lon,max_lat
    GET /api/locations/?in_bbox=-74.0,40.7,-73.9,40.8
    
    # Google format: lat_lo,lng_lo,lat_hi,lng_hi  
    GET /api/locations/?in_gbbox=40.7,-74.0,40.8,-73.9

Customization
-------------

Using Custom Location Model
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Configure your custom Location model:

.. code-block:: python

    # settings.py
    LOCATION_API_LOCATION_MODEL = "myapp.Location"

The views and the serializers use your custom model.

Custom Serializer Fields
~~~~~~~~~~~~~~~~~~~~~~~~~

Subclass the serializer to add custom fields:

.. code-block:: python

    # myapp/serializers.py
    from location_api.serializers import LocationSerializer

    class MyLocationSerializer(LocationSerializer):
        website = serializers.URLField()
        
        class Meta(LocationSerializer.Meta):
            fields = LocationSerializer.Meta.fields + ('website',)

    # Use in views
    from location_api.views import LocationViewSet
    
    class MyLocationViewSet(LocationViewSet):
        serializer_class = MyLocationSerializer

Pagination
----------

The API uses Django REST Framework's pagination. Default settings:

* Page size: 20 items
* Max page size: 100 items

Override in settings:

.. code-block:: python

    REST_FRAMEWORK = {
        'PAGE_SIZE': 50,
        'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    }

Error Responses
---------------

The API returns standard HTTP status codes:

* ``200`` - Success
* ``201`` - Created
* ``400`` - Bad Request (validation errors)
* ``404`` - Not Found
* ``500`` - Internal Server Error

Error response format:

.. code-block:: json

    {
        "detail": "Error message",
        "field_errors": {
            "name": ["This field is required."],
            "point": ["Invalid geometry."]
        }
    }

Rate Limiting
-------------

The package has no rate limiting. In production, add one of these:

* Django Ratelimit
* DRF throttling
* Nginx rate limiting

CORS Support
------------

For a frontend, add CORS headers with ``django-cors-headers``:

.. code-block:: python

    # settings.py
    INSTALLED_APPS = [
        # ...
        'corsheaders',
    ]
    
    MIDDLEWARE = [
        # ...
        'corsheaders.middleware.CorsMiddleware',
        'django.middleware.common.CommonMiddleware',
    ]
    
    CORS_ALLOWED_ORIGINS = [
        "http://localhost:3000",  # React dev server
        "https://yourdomain.com",
    ]