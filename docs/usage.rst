=====
Usage
=====

Setup and API
-------------

The readme has the setup steps and the API description:

* `Quick start`_ has the settings, the URLconf and the first requests.
* `Endpoints`_ lists the requests, the responses and the query parameters.
* `Permissions`_ describes who can read and who can write.
* `Custom Location model`_ describes how to add fields to the model and to
  the API.

.. _Quick start: https://github.com/carlosfunk/django-location-api#quick-start
.. _Endpoints: https://github.com/carlosfunk/django-location-api#endpoints
.. _Permissions: https://github.com/carlosfunk/django-location-api#permissions
.. _Custom Location model: https://github.com/carlosfunk/django-location-api#custom-location-model

Suppliers
---------

A ``SupplierAlias`` holds a regular expression that identifies a supplier.
``Supplier.objects.identify()`` finds a supplier from a string. It compares
the supplier name as plain text and ignores case. It skips an alias that is
not a valid regular expression.

.. code-block:: python

    from location_api_core.models import Supplier, SupplierAlias

    supplier = Supplier.objects.create(name="My Company")

    # The expression matches "My Company" and "MyCompany".
    SupplierAlias.objects.create(supplier=supplier, regex=r"my.?company")

    found_supplier = Supplier.objects.identify("MyCompany Ltd")

Models
------

``AbstractBaseLocation``
    * ``name`` - the location name, at most 255 characters
    * ``point`` - a PostGIS point
    * ``country_code`` - at most 3 characters, optional
    * ``gisprecision`` - free text, optional
    * ``attributes`` - a JSON field for other data
    * ``supplier`` - a foreign key to ``Supplier``. The column accepts NULL.
    * ``slug`` - ``save()`` writes it from the name and the supplier name
    * ``archived`` - when true, ``objects`` and the API hide the row.
      ``objects_with_archived`` includes archived rows.
    * ``search_vector`` - the full-text search vector. Database triggers write
      it.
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
  the table of each concrete ``AbstractBaseLocation`` subclass.
* The INSERT trigger writes ``search_vector`` for each new row. The UPDATE
  trigger writes it when ``name`` or ``attributes`` changes.
* The handler also fills ``search_vector`` for existing rows where it is NULL.

``location_api`` includes the migration for the column and the index. If you
use your own Location model, run ``makemigrations`` and then ``migrate`` after
an upgrade from a version before 0.3.0 to add the column and the index to your
table.

Admin
-----

``location_api`` registers ``Location``, ``Supplier`` and ``SupplierAlias`` in
the Django admin. The ``Supplier`` page edits the aliases of the supplier in
an inline table.

``location_api_core`` has no admin classes. If you use your own Location
model, register it in the ``admin.py`` of your app:

.. code-block:: python

    # your_app/admin.py
    from django.contrib import admin

    from .models import YourLocationModel


    @admin.register(YourLocationModel)
    class YourLocationModelAdmin(admin.ModelAdmin):
        list_display = ("name", "country_code", "supplier", "created")
        list_filter = ("country_code", "supplier")
        search_fields = ("name",)
