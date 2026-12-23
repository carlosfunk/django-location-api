=========
Changelog
=========

All notable changes to this project will be documented in this file.

The format is based on `Keep a Changelog <https://keepachangelog.com/en/1.0.0/>`_.

This project uses a custom versioning scheme in which the minor version number is bumped for breaking changes, and the patch version number is bumped for bug fixes, enhancements, and other non-breaking changes.

Once v1.0.0 is released, the versioning scheme will adhere to `Semantic Versioning <https://semver.org/spec/v2.0.0.html>`_.

[Unreleased]
============

Added
-----

- **Python 3.14 and Django 6.0**: CI tests Python 3.14 with Django 5.2 and
  Django 6.0, and Django 6.0 with Python 3.12 and 3.13. The package code has
  no change.
- **Django 6.0 setup**: Django 6.0 needs ``"django.contrib.postgres"`` in
  ``INSTALLED_APPS``. Without it, the system check ``postgres.E005`` fails for
  the ``search_vector`` field.

[0.3.1] - 2026-12-22
====================

Fixed
-----

- **search_vector backfill**: the ``post_migrate`` handler raised
  ``IndexError: Replacement index 0 out of range`` when a table had rows with
  a NULL ``search_vector``, so ``migrate`` exited non-zero and the rows stayed
  NULL. The backfill SQL is now built with one formatting pass.
- **Tables without the column**: when a concrete location table has no
  ``search_vector`` column (consumer migration not applied yet, or reversed),
  the handler removes its ``search_vector`` triggers and installs none. Before,
  it raised ``column "search_vector" does not exist``, and after a reverse
  migration the triggers stayed and every INSERT failed.
- **Tables that do not exist**: the handler skips a concrete location model
  whose table no migration has created yet.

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