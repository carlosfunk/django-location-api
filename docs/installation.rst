.. highlight:: shell

============
Installation
============

Requirements
------------

* Python 3.9 or later
* Django 4.2 or later
* A PostgreSQL database with the PostGIS extension
* The GDAL, GEOS and PROJ libraries
* ``djangorestframework``, ``djangorestframework-gis`` and ``django-filter``.
  ``pip`` installs them.

The `Requirements`_ section of the readme gives the minimum versions.

.. _Requirements: https://github.com/carlosfunk/django-location-api#requirements

Stable release
--------------

To install Django Location API, run this command in your terminal:

.. code-block:: console

    $ pip install django-location-api psycopg2-binary

This command installs the most recent release from PyPI.
``psycopg2-binary`` is the PostgreSQL driver. The package installs no driver.

If you do not have `pip`_, the `Python installation guide`_ describes how to
install it.

.. _pip: https://pip.pypa.io
.. _Python installation guide: http://docs.python-guide.org/en/latest/starting/installation/

Configuration
-------------

Django Location API has two apps:

``location_api_core``
    Has the abstract model ``AbstractBaseLocation`` and the models
    ``Supplier`` and ``SupplierAlias``.

``location_api``
    Has the concrete model ``Location``, the serializer, the views, the
    URLconfs and the admin classes. It needs ``location_api_core``.

To use the concrete model, add ``django.contrib.gis``,
``django.contrib.postgres``, ``rest_framework``, ``rest_framework_gis``,
``location_api_core`` and ``location_api`` to ``INSTALLED_APPS``. The
`Quick start`_ section of the readme has the settings and the URLconf.

To use your own Location model, replace ``location_api`` with your app in
``INSTALLED_APPS`` and set ``LOCATION_API_LOCATION_MODEL``. The
`Custom Location model`_ section of the readme has the steps.

.. _Quick start: https://github.com/carlosfunk/django-location-api#quick-start
.. _Custom Location model: https://github.com/carlosfunk/django-location-api#custom-location-model

From source
-----------

The source for Django Location API is in the `GitHub repo`_.

Clone the public repository:

.. code-block:: console

    $ git clone https://github.com/carlosfunk/django-location-api.git

Or download the `tarball`_ and extract it:

.. code-block:: console

    $ curl -OJL https://github.com/carlosfunk/django-location-api/tarball/main

Then run this command in the source directory:

.. code-block:: console

    $ pip install .

.. _GitHub repo: https://github.com/carlosfunk/django-location-api
.. _tarball: https://github.com/carlosfunk/django-location-api/tarball/main
