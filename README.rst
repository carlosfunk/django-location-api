===================
Django Location API
===================

.. image:: https://github.com/carlosfunk/django-location-api/actions/workflows/ci.yml/badge.svg
        :target: https://github.com/carlosfunk/django-location-api/actions/workflows/ci.yml
        :alt: CI Status

.. image:: https://img.shields.io/pypi/v/django-location-api.svg
        :target: https://pypi.python.org/pypi/django-location-api
        :alt: PyPI Version

.. image:: https://img.shields.io/pypi/pyversions/django-location-api.svg
        :target: https://pypi.python.org/pypi/django-location-api
        :alt: Python Versions

.. image:: https://img.shields.io/badge/django-4.2%20%7C%205.1%20%7C%205.2%20%7C%206.0-44B78B.svg
        :target: https://www.djangoproject.com/
        :alt: Django Versions

.. image:: https://img.shields.io/badge/license-BSD--3--Clause-blue.svg
        :target: https://github.com/carlosfunk/django-location-api/blob/main/LICENSE
        :alt: License

Django package for location services.

* Free software: BSD-3-Clause

Features
--------

* **Dual-app architecture**: Choose between abstract base models or concrete implementations
* **PostGIS integration**: Full GIS support for location data
* **Pluggable models**: Use your own Location model with the views and serializers of the package
* **Full-text search**: A PostgreSQL ``search_vector`` column with a GIN index, kept current by triggers
* **REST API**: Complete API endpoints with Django REST Framework
* **Admin integration**: Ready-to-use Django admin interfaces

Requirements
------------

* Python 3.9+ (CI tests 3.9 to 3.14)
* Django 4.2+ (CI tests 4.2, 5.1, 5.2 and 6.0)
* PostgreSQL with PostGIS extension
* Django REST Framework
* django-rest-framework-gis

Architecture
------------

django-location-api provides two Django apps:

**location_api_core**
    Contains abstract base models (``AbstractBaseLocation``, ``Supplier``, ``SupplierAlias``) 
    that you can inherit from in your own apps. Use this when you want to customize 
    the Location model.

**location_api**
    Contains a concrete ``Location`` model that inherits from ``AbstractBaseLocation``. 
    Use this for quick setup when you don't need customization.

Installation Options
--------------------

Option 1: Using Abstract Models
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Install only the core models and create your own Location model::

    INSTALLED_APPS = [
        ...,
        "rest_framework",
        "rest_framework_gis", 
        "location_api_core",  # Only install core
        "your_app",  # Your app with custom Location model
    ]

In your ``models.py``::

    from location_api_core.models import AbstractBaseLocation

    class YourLocationModel(AbstractBaseLocation):
        # Add your custom fields here
        custom_field = models.CharField(max_length=100)
        
        class Meta:
            ordering = ("name",)

Configure the API to use your model in ``settings.py``::

    LOCATION_API_LOCATION_MODEL = "your_app.YourLocationModel"

The value has the form ``"app_label.ModelName"``. The views and the serializer
of ``location_api`` read this setting to find the Location model. The default
is ``"location_api.Location"``.

Option 2: Using Concrete Models (Quick Start)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use the provided concrete Location model::

    INSTALLED_APPS = [
        ...,
        "rest_framework",
        "rest_framework_gis",
        "location_api_core",  # Core models
        "location_api",       # Concrete Location model
    ]

Quick Start
-----------

1.
  Install using pip::

      pip install django-location-api

  Or using your preferred package manager::

      # Using uv
      uv add django-location-api

      # Using poetry
      poetry add django-location-api

2. Add the required packages to your INSTALLED_APPS (see Installation Options above).

3. Include the location_api URL conf in your project urls.py::

    path("api/location/", include("location_api.urls.search")),
    path("api/", include("location_api.urls")),

   Put the ``search`` line first. In the other order, the detail route
   ``/api/location/{id}/`` matches ``/api/location/search/``.

4. (Optional) If using abstract models, configure your custom model::

    LOCATION_API_LOCATION_MODEL = "your_app.Location"

5. Run migrations to create the models::

    python manage.py migrate

6. Start the development server and visit the admin site to create locations.

7. Access the API endpoints:
   
   * ``/api/location/`` - List and create locations
   * ``/api/location/{id}/`` - Retrieve, update, delete specific location
   * ``/api/location/search/`` - Search locations

API Usage Examples
------------------

Creating a location via API::

    POST /api/location/
    {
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

Searching locations::

    GET /api/location/search/?term=park

Geographic queries (bounding box)::

    GET /api/location/?in_bbox=-74.0,40.7,-73.9,40.8

Full-Text Search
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

With Django 6.0, add ``"django.contrib.postgres"`` to ``INSTALLED_APPS``.
Without it, the system check ``postgres.E005`` fails for ``search_vector``.

The search endpoint reads the ``term`` query parameter:

* A request without ``term`` gets a 400 response.
* The view splits ``term`` on whitespace. A location matches when each word
  matches ``search_vector`` or is part of the supplier name.
* The view orders the results by rank, then by name, and returns at most 50.
* Each result has a ``label`` (the string form of the location) and a ``value``
  (``"{id}-{slug}"``).

Models
------

**AbstractBaseLocation**
    Base abstract model with common location fields:
    
    * ``name`` - Location name
    * ``point`` - PostGIS Point field for coordinates  
    * ``country_code`` - ISO country code
    * ``created/modified`` - Timestamps
    * ``attributes`` - JSON field for additional data
    * ``archived`` - Soft delete flag
    * ``search_vector`` - Full-text search vector, written by database triggers
    * ``supplier`` - Foreign key to Supplier

**Supplier**
    Represents location suppliers/operators:
    
    * ``name`` - Supplier name
    * Built-in ``identify()`` method for string matching

**SupplierAlias**
    Regex patterns for supplier identification:
    
    * ``regex`` - Pattern for matching
    * ``supplier`` - Foreign key to Supplier

Development
-----------

This project uses `uv <https://docs.astral.sh/uv/>`_ for dependency management
and ships a Docker Compose setup that provides PostgreSQL + PostGIS and the
full test environment.

Install dependencies locally (for formatting / linting only — the test
suite requires PostGIS, which is easiest to get via Docker)::

    uv sync

Run the test suite under Docker::

    docker compose run --rm django python ./runtests.py

Run the example projects (see ``examples/`` for walkthroughs)::

    # Basic example (concrete Location model) — http://localhost:8000
    docker compose run --rm django python examples/basic/manage.py migrate
    docker compose up django

    # Custom example (AbstractBaseLocation + extra fields) — http://localhost:8001
    docker compose run --rm -T custom-example python examples/custom/manage.py migrate
    docker compose --profile custom up custom-example

Format and lint::

    uv run invoke format
    uv run invoke lint

Create / update migrations for the concrete ``location_api`` app::

    docker compose run --rm django python examples/basic/manage.py makemigrations location_api

See `CONTRIBUTING.rst`_ for the contribution and release steps.
See `CHANGELOG.rst`_ for the changes in each version.

.. _`CONTRIBUTING.rst`: https://github.com/carlosfunk/django-location-api/blob/main/CONTRIBUTING.rst
.. _`CHANGELOG.rst`: https://github.com/carlosfunk/django-location-api/blob/main/CHANGELOG.rst

Used by
-------

* `Gassy <https://www.gassy.co.nz/>`_ is a fuel price comparison site for New
  Zealand. It uses ``location_api_core`` with its own ``Location`` model (the
  abstract-model option).
* `Geo EV <https://geoev.nz/>`_ is an EV charger map for New Zealand. It uses
  this package.

Credits
-------

This package was created with Cookiecutter_ and the `briggySmalls/cookiecutter-pypackage`_ project template.

.. _Cookiecutter: https://github.com/audreyr/cookiecutter
.. _`briggySmalls/cookiecutter-pypackage`: https://github.com/briggySmalls/cookiecutter-pypackage
