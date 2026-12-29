=========
Changelog
=========

All notable changes to this project will be documented in this file.

The format is based on `Keep a Changelog <https://keepachangelog.com/en/1.0.0/>`_.

This project uses a custom versioning scheme in which the minor version number is bumped for breaking changes, and the patch version number is bumped for bug fixes, enhancements, and other non-breaking changes.

Once v1.0.0 is released, the versioning scheme will adhere to `Semantic Versioning <https://semver.org/spec/v2.0.0.html>`_.

[Unreleased]
============

Changed
-------

- **Breaking: anonymous clients cannot write**: ``LocationViewSet`` sets
  ``permission_classes`` to ``[IsAuthenticatedOrReadOnly]``. An anonymous
  POST, PUT, PATCH or DELETE gets a 403 response, or a 401 response when the
  first authentication class sends a ``WWW-Authenticate`` header. GET requests
  work as before. Before this version, the view used the DRF default
  ``AllowAny`` and anonymous clients could create, change and delete
  locations. To restore the old behaviour, subclass ``LocationViewSet``, set
  ``permission_classes = [AllowAny]`` and register the subclass on your own
  router in place of ``include("location_api.urls")``. The "Permissions"
  section of ``README.rst`` has the code.

Fixed
-----

- **Supplier.objects.identify() and supplier names**: the method used the
  supplier name as a regular expression. A supplier named ``(`` raised
  ``re.error`` and a supplier named ``.`` matched each string. The method now
  compares the name as plain text and ignores case as before.
- **Supplier.objects.identify() and bad aliases**: a ``SupplierAlias`` whose
  ``regex`` is not a valid regular expression raised ``re.error``. The method
  now skips that alias.
- **docker compose**: ``docker-compose.yml`` and CI use the image
  ``postgis/postgis:17-3.5``. The ``latest`` image is PostgreSQL 18, which
  exits when a volume is at ``/var/lib/postgresql/data``.
- **docker-entrypoint.sh**: the script runs ``exec "$@"``, so a quoted
  argument with a space stays one argument.

Added
-----

- **Python 3.14 and Django 6.0**: CI tests Python 3.14 with Django 5.2 and
  Django 6.0, and Django 6.0 with Python 3.12 and 3.13. The package code has
  no change.
- **Django 6.1 and the newest DRF packages**: CI tests Django 6.1 with Python
  3.12 to 3.14. Three more CI rows install the newest ``djangorestframework``,
  ``djangorestframework-gis`` and ``django-filter``.
- **Python 3.15**: CI tests Python 3.15 with Django 5.2, 6.0 and 6.1.
- **Django 6.0 setup**: Django 6.0 needs ``"django.contrib.postgres"`` in
  ``INSTALLED_APPS``. Without it, the system check ``postgres.E005`` fails for
  the ``search_vector`` field.

[0.3.1] - 2026-12-22
====================

Fixed
-----

- **search_vector backfill**: the ``post_migrate`` handler raised
  ``IndexError: Replacement index 0 out of range`` when a table had rows with
  a NULL ``search_vector``. ``migrate`` exited non-zero and the rows stayed
  NULL. The handler now builds the backfill SQL with one formatting pass.
- **Tables without the column**: when a concrete location table has no
  ``search_vector`` column, the handler removes its ``search_vector`` triggers
  and installs none. The column is absent before the consumer migration and
  after its reverse. Before this version, the handler raised
  ``column "search_vector" does not exist``. After a reverse migration, the
  triggers stayed and each INSERT failed.
- **Tables that do not exist**: the handler skips a concrete location model
  that has no table yet.

[0.3.0] - 2026-06-20
====================

Added
-----

- **Postgres full-text search on Location**: New ``search_vector``
  ``SearchVectorField`` on ``AbstractBaseLocation`` with a GIN index. The
  vector combines ``name`` (weight A) with string and numeric values from
  ``attributes`` JSONField (weight B), so attribute contents are
  searchable out of the box without per-project configuration.
- **Auto-installed trigger**: ``location_api_core`` wires a
  ``post_migrate`` signal that installs (and refreshes on every migrate) a
  Postgres trigger on each concrete ``AbstractBaseLocation`` subclass's
  table. Existing rows are backfilled on first run. Consumers only need to
  ``makemigrations`` after upgrading to pick up the new column and index.

Changed
-------

- **LocationSearchView** now uses ``SearchQuery`` /  ``SearchRank`` against
  the new ``search_vector`` (web-search syntax, ``simple`` FTS config),
  ordered by rank. Supplier name remains searchable via an OR'd
  ``icontains`` fallback, since supplier rename propagation is
  deliberately not part of the vector.

[0.2.0] - 2025-08-19
====================

Added
-----

- **AbstractBaseLocation**: Abstract base model for custom Location implementations

Changed
-------

- **Dual-app architecture**: Split package into ``location_api_core`` and ``location_api`` apps
- **Pluggable models**: Pluggable views and serializers to work with custom Location models via ``LOCATION_API_LOCATION_MODEL`` setting
- Relaxed package versions

[0.1.1] - 2025-08-14
====================

Changed
-------

- Add archived flag to Location
- Switch from poetry to uv

[0.1.0] - 2025-01-22
====================

- Initial release with single-app architecture
- Location, Supplier, and SupplierAlias models
- REST API endpoints
- Admin integration