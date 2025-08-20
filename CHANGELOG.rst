=========
Changelog
=========

All notable changes to this project will be documented in this file.

The format is based on `Keep a Changelog <https://keepachangelog.com/en/1.0.0/>`_.

This project uses a custom versioning scheme in which the minor version number is bumped for breaking changes, and the patch version number is bumped for bug fixes, enhancements, and other non-breaking changes.

Once v1.0.0 is released, the versioning scheme will adhere to `Semantic Versioning <https://semver.org/spec/v2.0.0.html>`_.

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