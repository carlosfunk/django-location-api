.. highlight:: shell

============
Installation
============

Requirements
------------

* Python 3.9+
* Django 4.2+
* PostgreSQL with PostGIS extension
* Django REST Framework
* django-rest-framework-gis

Stable release
--------------

To install Django Location API, run this command in your terminal:

.. code-block:: console

    $ pip install django-location-api

Use this method. It installs the most recent stable release.

If you do not have `pip`_, the `Python installation guide`_ describes how to
install it.

.. _pip: https://pip.pypa.io
.. _Python installation guide: http://docs.python-guide.org/en/latest/starting/installation/

Configuration
-------------

Django Location API has two apps. You can use them separately or together:

``location_api_core``
    Has the abstract base models.

``location_api``
    Has the concrete Location model.

Installation Options
--------------------

Option 1: Using Abstract Models (Recommended)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use this option to customize the Location model or to avoid ContentType conflicts:

1. Add to ``INSTALLED_APPS``:

.. code-block:: python

    INSTALLED_APPS = [
        # ... other apps
        "rest_framework",
        "rest_framework_gis",
        "location_api_core",  # Only install core
        "your_app",           # Your app with custom Location
    ]

2. Define your custom Location model:

.. code-block:: python

    # your_app/models.py
    from location_api_core.models import AbstractBaseLocation

    class Location(AbstractBaseLocation):
        # Add your custom fields
        custom_field = models.CharField(max_length=100)
        
        class Meta:
            ordering = ("name",)

3. Set your model for the API:

.. code-block:: python

    # settings.py
    LOCATION_API_LOCATION_MODEL = "your_app.Location"

Option 2: Using Concrete Models (Quick Start)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use this option for a setup without customization:

.. code-block:: python

    INSTALLED_APPS = [
        # ... other apps
        "rest_framework",
        "rest_framework_gis", 
        "location_api_core",  # Core models
        "location_api",       # Concrete Location model
    ]


From source
-----------

The source for Django Location API is in the `Github repo`_.

Clone the public repository:

.. code-block:: console

    $ git clone git://github.com/carlosfunk/django-location-api

Or download the `tarball`_:

.. code-block:: console

    $ curl -OJL https://github.com/carlosfunk/django-location-api/tarball/master

Then install the source with:

.. code-block:: console

    $ pip install .

.. _Github repo: https://github.com/carlosfunk/django-location-api
.. _tarball: https://github.com/carlosfunk/django-location-api/tarball/master
