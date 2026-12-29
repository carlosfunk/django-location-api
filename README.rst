===================
Django Location API
===================

.. image:: https://github.com/carlosfunk/django-location-api/actions/workflows/ci.yml/badge.svg
        :target: https://github.com/carlosfunk/django-location-api/actions/workflows/ci.yml
        :alt: CI Status

.. image:: https://img.shields.io/pypi/v/django-location-api.svg
        :target: https://pypi.org/project/django-location-api/
        :alt: PyPI Version

.. image:: https://img.shields.io/badge/license-BSD--3--Clause-blue.svg
        :target: https://github.com/carlosfunk/django-location-api/blob/main/LICENSE
        :alt: License

``django-location-api`` adds a ``Location`` model and a GeoJSON REST API to a
Django project. The API filters locations by a bounding box and finds them
with full-text search.

The package is for developers who store named points on a map, such as fuel
stations or EV chargers. It needs Python 3.9 or later, Django 4.2 or later and
PostgreSQL with PostGIS. It does not work on other databases.

Installation
------------

.. code-block:: bash

    pip install django-location-api psycopg2-binary

``psycopg2-binary`` is the PostgreSQL driver. The package installs no driver.
GeoDjango needs the GDAL, GEOS and PROJ libraries. See `Requirements`_.

Quick start
-----------

1. Create a project and start a PostGIS database:

   .. code-block:: bash

       django-admin startproject mysite .
       docker run -d --name location-api-db -p 5432:5432 \
         -e POSTGRES_DB=location_api -e POSTGRES_USER=location_api \
         -e POSTGRES_PASSWORD=location_api postgis/postgis

   The image creates the PostGIS extension in the database.

2. Add these lines at the end of ``mysite/settings.py``. They add six apps to
   the ``INSTALLED_APPS`` list of ``startproject`` and replace ``DATABASES``.

   .. code-block:: python

       INSTALLED_APPS += [
           "django.contrib.gis",
           "django.contrib.postgres",
           "rest_framework",
           "rest_framework_gis",
           "location_api_core",
           "location_api",
       ]

       DATABASES = {
           "default": {
               "ENGINE": "django.contrib.gis.db.backends.postgis",
               "NAME": "location_api",
               "USER": "location_api",
               "PASSWORD": "location_api",
               "HOST": "localhost",
           }
       }

3. In ``mysite/urls.py``, add ``include`` to the import and add the two
   ``path`` lines for the API to ``urlpatterns``. Keep the ``admin`` line.

   .. code-block:: python

       from django.contrib import admin
       from django.urls import include, path

       urlpatterns = [
           path("admin/", admin.site.urls),
           path("api/location/", include("location_api.urls.search")),
           path("api/", include("location_api.urls")),
       ]

   Put the ``search`` line first. In the other order, the detail route
   ``/api/location/{id}/`` matches ``/api/location/search/`` and the search
   request gets a 404 response.

   **Anonymous clients can create, change and delete locations by default.**
   See `Permissions`_ before you deploy.

4. Create the tables and start the server:

   .. code-block:: bash

       python manage.py migrate
       python manage.py runserver

   The output of ``migrate`` includes the line
   ``Applying location_api.0003_location_search_vector... OK``.

   Leave the server running. Run the next commands in a second terminal.

5. Create a location. ``coordinates`` holds the longitude, then the latitude.

   .. code-block:: bash

       curl -s -X POST http://localhost:8000/api/location/ \
         -H "Content-Type: application/json" \
         -d '{
               "name": "Central Park",
               "point": {"type": "Point", "coordinates": [-73.965355, 40.782865]},
               "country_code": "US",
               "attributes": {"type": "park", "area": "843 acres"}
             }' \
         | python -m json.tool

   The response has the status 201:

   .. code-block:: json

       {
           "id": 1,
           "type": "Feature",
           "geometry": {
               "type": "Point",
               "coordinates": [
                   -73.965355,
                   40.782865
               ]
           },
           "properties": {
               "country_code": "US",
               "gisprecision": "",
               "url": "http://localhost:8000/api/location/1/",
               "name": "Central Park",
               "supplier": null,
               "attributes": {
                   "type": "park",
                   "area": "843 acres"
               }
           }
       }

   A supplier is the brand or the operator of a location, for example a fuel
   brand or a charging network. This location has no supplier.

6. Search for a whole word of the name or of an attribute value:

   .. code-block:: bash

       curl -s "http://localhost:8000/api/location/search/?term=park"

   .. code-block:: json

       [{"label":"Central Park","value":"1-central-park"}]

7. List the locations in a bounding box. The order of the values is
   ``min_lon,min_lat,max_lon,max_lat``.

   .. code-block:: bash

       curl -s "http://localhost:8000/api/location/?in_bbox=-74.0,40.7,-73.9,40.8" \
         | python -m json.tool

   The response is a ``FeatureCollection``. Its one feature is the ``Feature``
   of step 5. The text below is a shortened form of the response.

   .. code-block:: text

       {
           "type": "FeatureCollection",
           "features": [
               {"id": 1, "type": "Feature", ...}
           ]
       }

The commands and the responses above come from a run on Python 3.13.11,
Django 6.1.4, Django REST Framework (DRF) 3.18.3, PostgreSQL 18.7 and
PostGIS 3.7.0.

Permissions
-----------

**Anonymous clients can create, change and delete locations by default.** The
views set no ``permission_classes``, so the ``DEFAULT_PERMISSION_CLASSES``
setting of DRF applies. Its default is ``AllowAny``.

To make the API read-only for anonymous clients, add this to ``settings.py``:

.. code-block:: python

    REST_FRAMEWORK = {
        "DEFAULT_PERMISSION_CLASSES": [
            "rest_framework.permissions.IsAuthenticatedOrReadOnly",
        ],
    }

With this setting, an anonymous POST or DELETE gets a 403 response and GET
requests work as before. The setting applies to each DRF view of the project.

Requirements
------------

=======================  ===========================  =============
Component                Tested in CI                 Minimum
=======================  ===========================  =============
Python                   3.9 to 3.13                  3.9
Django                   4.2, 5.1, 5.2                4.2
Django REST Framework    3.14.0                       3.13.0
djangorestframework-gis  1.0                          0.18
django-filter            24.3                         21.1
PostgreSQL with PostGIS  ``postgis/postgis``, no tag  None declared
=======================  ===========================  =============

``uv.lock`` sets the tested versions of the three DRF-related packages. CI
runs Django 4.2 on Python 3.9 to 3.12, and Django 5.1 and 5.2 on Python 3.10
to 3.13. CI does not run Django 6. Django 6.1 stops with the error
``postgres.E005`` when ``django.contrib.postgres`` is not in ``INSTALLED_APPS``.

System requirements:

* A PostgreSQL database with the PostGIS extension.
* The GDAL, GEOS and PROJ libraries. GeoDjango loads them. On Debian, the
  packages ``binutils``, ``libproj-dev`` and ``gdal-bin`` install them.

Endpoints
---------

The paths below use the URLconf of the quick start.

.. list-table::
   :header-rows: 1

   * - Request
     - Response
   * - ``GET /api/``
     - A JSON object with the URL of the location list.
   * - ``GET /api/location/``
     - A GeoJSON ``FeatureCollection`` of the locations that are not archived.
   * - ``POST /api/location/``
     - The status 201 and the new location as a GeoJSON ``Feature``.
   * - ``GET``, ``PUT``, ``PATCH /api/location/{id}/``
     - One location as a GeoJSON ``Feature``.
   * - ``DELETE /api/location/{id}/``
     - The status 204. The request deletes the row.
   * - ``GET /api/location/search/?term=``
     - A JSON list of at most 50 objects with ``label`` and ``value``.

``GET /api/location/`` reads two optional query parameters:

* ``in_bbox=min_lon,min_lat,max_lon,max_lat``
* ``in_gbbox=min_lat,min_lon,max_lat,max_lon``

Both filter by a bounding box. Only the order of the values differs.

``GET /api/location/search/`` reads the ``term`` query parameter:

* A request without ``term`` gets a 400 response.
* The view splits ``term`` on whitespace. A location matches when each word is
  a whole word of the name or of an attribute value, or is part of the
  supplier name.
* The view orders the results by rank, then by name.
* Each result has a ``label`` (the string form of the location) and a ``value``
  (``"{id}-{slug}"``).

Limitations
-----------

* Anonymous clients can write by default. See `Permissions`_.
* The package works only on PostgreSQL with PostGIS. It uses a PostGIS point
  column, a ``tsvector`` column, a GIN index and PL/pgSQL triggers.
* The search matches whole words and ignores case. ``term=par`` does not find
  "Central Park". The search has no prefix match and no stemming.
* The search returns at most 50 results and has no parameter for more.
* The package sets no pagination. ``GET /api/location/`` returns each matching
  location in one response unless the project sets DRF pagination.
* The API does not write ``supplier``. Set it in the Django admin or in
  Python code.
* The API has no endpoint to archive a location. DELETE deletes the row. Call
  ``location.archive()`` in Python code to hide a location and keep the row.
* The package does not geocode. A client sends the coordinates.
* The package is in alpha status (``Development Status :: 3 - Alpha``). Read
  `CHANGELOG.rst`_ before an upgrade.

Custom Location model
---------------------

The package has two Django apps. ``location_api_core`` has the abstract model
``AbstractBaseLocation`` and the models ``Supplier`` and ``SupplierAlias``.
``location_api`` has the concrete model ``Location``, the serializer, the
views, the URLconfs and the admin classes.

To add fields, define a model in your own app. The name ``your_app`` below is
a placeholder for the name of that app.

.. code-block:: python

    # your_app/models.py
    from django.contrib.gis.db import models
    from location_api_core.models import AbstractBaseLocation


    class YourLocationModel(AbstractBaseLocation):
        custom_field = models.CharField(max_length=100)

In ``INSTALLED_APPS``, replace ``"location_api"`` with ``"your_app"``. Then
set the model in ``settings.py``:

.. code-block:: python

    LOCATION_API_LOCATION_MODEL = "your_app.YourLocationModel"

The default is ``"location_api.Location"``. Run ``makemigrations`` and
``migrate`` for your app.

The URLconf of the quick start works with a custom model. The serializer of
``location_api`` has a fixed field list, so the API does not read or write
``custom_field``. To add a field to the API, subclass ``LocationSerializer``
and ``LocationViewSet`` and register the view set in your own router. The
`custom example`_ does this.

Since version 0.3.0, ``AbstractBaseLocation`` has PostgreSQL full-text search.
Run ``makemigrations`` and then ``migrate`` after an upgrade from a version
before 0.3.0. This adds the search column and its index to your table.

Links
-----

* `examples/`_ has two Django projects that run in Docker Compose: one with
  the concrete model and one with a custom model.
* `docs/usage.rst`_ lists the model fields and describes the triggers of the
  full-text search.
* `CHANGELOG.rst`_ lists the changes in each version.
* `CONTRIBUTING.rst`_ has the development setup, the test commands and the
  release steps.
* The license is `BSD-3-Clause`_.
* Cookiecutter_ and the `briggySmalls/cookiecutter-pypackage`_ template
  created the first version of this package.

.. _`examples/`: https://github.com/carlosfunk/django-location-api/tree/main/examples
.. _`custom example`: https://github.com/carlosfunk/django-location-api/tree/main/examples/custom
.. _`docs/usage.rst`: https://github.com/carlosfunk/django-location-api/blob/main/docs/usage.rst
.. _`CHANGELOG.rst`: https://github.com/carlosfunk/django-location-api/blob/main/CHANGELOG.rst
.. _`CONTRIBUTING.rst`: https://github.com/carlosfunk/django-location-api/blob/main/CONTRIBUTING.rst
.. _`BSD-3-Clause`: https://github.com/carlosfunk/django-location-api/blob/main/LICENSE
.. _Cookiecutter: https://github.com/audreyr/cookiecutter
.. _`briggySmalls/cookiecutter-pypackage`: https://github.com/briggySmalls/cookiecutter-pypackage

Used by
-------

* `Gassy <https://www.gassy.co.nz/>`_ is a fuel price comparison site for New
  Zealand. It uses ``location_api_core`` with its own ``Location`` model.
* `Geo EV <https://geoev.nz/>`_ is an EV charger map for New Zealand. It uses
  this package.
