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

This is the preferred method to install Django Location API, as it will always install the most recent stable release.

If you don't have `pip`_ installed, this `Python installation guide`_ can guide
you through the process.

.. _pip: https://pip.pypa.io
.. _Python installation guide: http://docs.python-guide.org/en/latest/starting/installation/

Configuration
-------------

Django Location API provides two apps that can be used separately or together:

**location_api_core**
    Contains abstract base models for inheritance

**location_api** 
    Contains concrete Location model implementation

Installation Options
--------------------

Option 1: Using Abstract Models (Recommended)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use this approach when you want to customize the Location model or avoid ContentType conflicts:

1. Add to ``INSTALLED_APPS``:

.. code-block:: python

    INSTALLED_APPS = [
        # ... other apps
        "rest_framework",
        "rest_framework_gis",
        "location_api_core",  # Only install core
        "your_app",           # Your app with custom Location
    ]

2. Create your custom Location model:

.. code-block:: python

    # your_app/models.py
    from location_api_core.models import AbstractBaseLocation

    class Location(AbstractBaseLocation):
        # Add your custom fields
        custom_field = models.CharField(max_length=100)
        
        class Meta:
            ordering = ("name",)

3. Configure the API to use your model:

.. code-block:: python

    # settings.py
    LOCATION_API_LOCATION_MODEL = "your_app.Location"

Option 2: Using Concrete Models (Quick Start)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use this approach for quick setup without customization:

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

The source for Django Location API can be downloaded from the `Github repo`_.

You can either clone the public repository:

.. code-block:: console

    $ git clone git://github.com/carlosfunk/django-location-api

Or download the `tarball`_:

.. code-block:: console

    $ curl -OJL https://github.com/carlosfunk/django-location-api/tarball/master

Once you have a copy of the source, you can install it with:

.. code-block:: console

    $ pip install .

.. _Github repo: https://github.com/carlosfunk/django-location-api
.. _tarball: https://github.com/carlosfunk/django-location-api/tarball/master
