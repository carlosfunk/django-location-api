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

``django-location-api`` gives a Django project on PostgreSQL with PostGIS a
``Location`` model and a GeoJSON REST API with bounding-box filters and
full-text search. It is for developers who store named points on a map.

.. code-block:: bash

    pip install django-location-api psycopg2-binary

The package does not install a PostgreSQL driver. The example below uses
``psycopg2-binary``. See `Prerequisites`_ for the system libraries.

Example
-------

1. Add the apps and a PostGIS database to ``settings.py``:

   .. code-block:: python

       INSTALLED_APPS = [
           "django.contrib.auth",
           "django.contrib.contenttypes",
           "django.contrib.gis",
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

2. Add the URL conf to ``urls.py``. Put the ``search`` line first. In the
   other order, the detail route ``/api/location/{id}/`` matches
   ``/api/location/search/`` and the search request gets a 404 response.

   .. code-block:: python

       from django.urls import include, path

       urlpatterns = [
           path("api/location/", include("location_api.urls.search")),
           path("api/", include("location_api.urls")),
       ]

3. Create the tables and start the server:

   .. code-block:: bash

       python manage.py migrate
       python manage.py runserver

   The output of ``migrate`` ends with these lines. The earlier lines are
   omitted.

   .. code-block:: text

       Applying location_api_core.0001_initial... OK
       Applying location_api.0001_initial... OK
       Applying location_api.0002_location_archived... OK
       Applying location_api.0003_location_search_vector... OK

4. Create a location. ``coordinates`` holds the longitude, then the latitude.

   .. code-block:: bash

       curl -s -X POST http://localhost:8000/api/location/ \
         -H "Content-Type: application/json" \
         -d '{"name": "Central Park", "point": {"type": "Point", "coordinates": [-73.965355, 40.782865]}, "country_code": "US", "attributes": {"type": "park", "area": "843 acres"}}' \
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

5. Search by a word of the name or of an attribute value:

   .. code-block:: bash

       curl -s "http://localhost:8000/api/location/search/?term=park"

   .. code-block:: json

       [{"label":"Central Park","value":"1-central-park"}]

6. List the locations in a bounding box. The order of the values is
   ``min_lon,min_lat,max_lon,max_lat``.

   .. code-block:: bash

       curl -s "http://localhost:8000/api/location/?in_bbox=-74.0,40.7,-73.9,40.8" \
         | python -m json.tool

   .. code-block:: json

       {
           "type": "FeatureCollection",
           "features": [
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
                           "area": "843 acres",
                           "type": "park"
                       }
                   }
               }
           ]
       }

   A box that does not contain the point, such as ``in_bbox=0,0,1,1``, returns
   ``{"type":"FeatureCollection","features":[]}``.

The commands and the responses above come from a run on Python 3.13.11,
Django 4.2.6, Django REST Framework 3.14.0, PostgreSQL 18.7 and PostGIS 3.7.0.

Compatibility
-------------

.. list-table::
   :header-rows: 1

   * - Component
     - Tested in CI
     - Minimum declared
   * - Python
     - 3.9, 3.10, 3.11, 3.12, 3.13
     - 3.9 (``requires-python = ">=3.9,<4"``)
   * - Django
     - 4.2, 5.1, 5.2
     - 4.2 (``django>=4.2``)
   * - Django REST Framework
     - 3.14.0 (the version in ``uv.lock``)
     - 3.13.0 (``djangorestframework>=3.13.0``)
   * - djangorestframework-gis
     - 1.0 (the version in ``uv.lock``)
     - 0.18 (``djangorestframework-gis>=0.18``)
   * - django-filter
     - 24.3 (the version in ``uv.lock``)
     - 21.1 (``django-filter>=21.1``)
   * - PostgreSQL
     - The ``postgis/postgis`` image without a tag
     - None declared
   * - PostGIS
     - The ``postgis/postgis`` image without a tag
     - None declared

CI runs Django 4.2 on Python 3.9 to 3.12. It runs Django 5.1 and 5.2 on
Python 3.10 to 3.13. The ``postgis/postgis`` image used for the example above
holds PostgreSQL 18.7 and PostGIS 3.7.0.

Prerequisites
-------------

* A PostgreSQL database with the PostGIS extension.
* The GDAL, GEOS and PROJ system libraries. GeoDjango loads them. On Debian,
  the packages ``binutils``, ``libproj-dev`` and ``gdal-bin`` install them.
* A PostgreSQL driver for Django, for example ``psycopg2-binary``.
* ``pip`` installs the Python requirements: ``django``,
  ``djangorestframework``, ``djangorestframework-gis`` and ``django-filter``.

Endpoints
---------

The paths below use the URL conf of the example.

.. list-table::
   :header-rows: 1

   * - Path
     - Methods
     - Default permission
     - Returns
   * - ``/api/``
     - GET
     - ``AllowAny``
     - The API root of the DRF router: a JSON object with the URL of the
       location list.
   * - ``/api/location/``
     - GET, POST
     - ``AllowAny``
     - GET returns a GeoJSON ``FeatureCollection`` of the locations that are
       not archived. POST creates a location and returns it as a GeoJSON
       ``Feature`` with the status 201.
   * - ``/api/location/{id}/``
     - GET, PUT, PATCH, DELETE
     - ``AllowAny``
     - One location as a GeoJSON ``Feature``. DELETE deletes the row and
       returns the status 204.
   * - ``/api/location/search/``
     - GET
     - ``AllowAny``
     - A JSON list of at most 50 objects with ``label`` and ``value``.

Each view also answers HEAD and OPTIONS. The views set no
``permission_classes``, so the ``DEFAULT_PERMISSION_CLASSES`` setting of Django
REST Framework applies. Its default is ``AllowAny``.

``GET /api/location/`` reads two optional query parameters:

* ``in_bbox=min_lon,min_lat,max_lon,max_lat``
* ``in_gbbox=min_lat,min_lon,max_lat,max_lon``

``GET /api/location/search/`` reads the ``term`` query parameter:

* A request without ``term`` gets a 400 response.
* The view splits ``term`` on whitespace. A location matches when each word
  matches ``search_vector`` or is part of the supplier name.
* The view orders the results by rank, then by name, and returns at most 50.
* Each result has a ``label`` (the string form of the location) and a ``value``
  (``"{id}-{slug}"``).

Limits and when not to use it
-----------------------------

* **Anonymous clients can create, change and delete locations by default.**
  To make the API read-only for anonymous clients, add this to
  ``settings.py``:

  .. code-block:: python

      REST_FRAMEWORK = {
          "DEFAULT_PERMISSION_CLASSES": [
              "rest_framework.permissions.IsAuthenticatedOrReadOnly",
          ],
      }

  With this setting, an anonymous POST or DELETE gets a 403 response and GET
  requests work as before. The setting applies to each DRF view of the
  project.
* The package works only on PostgreSQL with PostGIS. It uses a PostGIS point
  column, a ``tsvector`` column, a GIN index and PL/pgSQL triggers.
* The search matches whole words and ignores case. ``term=par`` does not find
  "Central Park". The search has no prefix match and no stemming. Only the
  supplier name matches on a part of a word.
* The search returns at most 50 results and has no parameter for more.
* The package sets no pagination. ``GET /api/location/`` returns each matching
  location in one response unless the project sets DRF pagination.
* The API does not write ``supplier``. The field is read-only in the
  serializer. Set it in the Django admin or in Python code.
* The API has no endpoint to archive a location. DELETE deletes the row. Call
  ``location.archive()`` in Python code to hide a location and keep the row.
* The package does not geocode. A client sends the coordinates.
* The package has the classifier ``Development Status :: 3 - Alpha``. Read
  `CHANGELOG.rst`_ before an upgrade.

Use your own Location model
---------------------------

The package has two Django apps:

``location_api_core``
    The abstract model ``AbstractBaseLocation`` and the models ``Supplier``
    and ``SupplierAlias``.

``location_api``
    The concrete model ``Location``, the serializer, the views, the URL confs
    and the admin classes.

To add fields, leave ``location_api`` out of ``INSTALLED_APPS`` and define a
model in your app:

.. code-block:: python

    from django.contrib.gis.db import models
    from location_api_core.models import AbstractBaseLocation


    class YourLocationModel(AbstractBaseLocation):
        custom_field = models.CharField(max_length=100)

Then set the model in ``settings.py``:

.. code-block:: python

    LOCATION_API_LOCATION_MODEL = "your_app.YourLocationModel"

The value has the form ``"app_label.ModelName"``. The default is
``"location_api.Location"``. The serializer and the views of ``location_api``
read this setting to find the Location model. Run ``makemigrations`` and
``migrate`` for your app. The `custom example`_ is a project that uses this
option.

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
    * ``archived`` - the soft delete flag. ``objects`` excludes archived rows.
      ``objects_with_archived`` includes them.
    * ``search_vector`` - the full-text search vector, written by database
      triggers
    * ``created`` and ``modified`` - timestamps

``Supplier``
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

Version 0.3.0 adds PostgreSQL full-text search to ``AbstractBaseLocation``.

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
the upgrade to add the column and the index to your table.

More
----

* `examples/`_ has two Django projects that run in Docker Compose: one with
  the concrete model and one with a custom model.
* `CHANGELOG.rst`_ lists the changes in each version.
* `CONTRIBUTING.rst`_ has the development setup, the test commands and the
  release steps. The tests run with
  ``docker compose run --rm django python ./runtests.py``.
* The license is `BSD-3-Clause`_.

.. _`examples/`: https://github.com/carlosfunk/django-location-api/tree/main/examples
.. _`custom example`: https://github.com/carlosfunk/django-location-api/tree/main/examples/custom
.. _`CHANGELOG.rst`: https://github.com/carlosfunk/django-location-api/blob/main/CHANGELOG.rst
.. _`CONTRIBUTING.rst`: https://github.com/carlosfunk/django-location-api/blob/main/CONTRIBUTING.rst
.. _`BSD-3-Clause`: https://github.com/carlosfunk/django-location-api/blob/main/LICENSE

Used by
-------

* `Gassy <https://www.gassy.co.nz/>`_ is a fuel price comparison site for New
  Zealand. It uses ``location_api_core`` with its own ``Location`` model.
* `Geo EV <https://geoev.nz/>`_ is an EV charger map for New Zealand. It uses
  this package.

Credits
-------

This package was created with Cookiecutter_ and the `briggySmalls/cookiecutter-pypackage`_ project template.

.. _Cookiecutter: https://github.com/audreyr/cookiecutter
.. _`briggySmalls/cookiecutter-pypackage`: https://github.com/briggySmalls/cookiecutter-pypackage
