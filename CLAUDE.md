# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is django-location-api, a Django package providing location services with PostGIS integration. The project uses a dual-app architecture that allows users to choose between abstract base models or concrete implementations.

## Architecture

The project consists of two main Django apps:

- **location_api_core**: Contains abstract base models (`AbstractBaseLocation`, `Supplier`, `SupplierAlias`) that can be inherited by other apps. Use when customization of the Location model is needed.
- **location_api**: Contains a concrete `Location` model that inherits from `AbstractBaseLocation`. Use for quick setup without customization.

Key architectural patterns:
- Uses PostGIS for geographic data storage and queries
- Implements a supplier identification system with regex-based aliases
- Soft delete functionality via `archived` field with custom managers (`ActiveManager`)
- Django REST Framework for API endpoints with GIS support
- Configurable location model via `LOCATION_API_LOCATION_MODEL` setting

## Development Commands

### Environment Setup
```bash
# Install dependencies
uv sync

# Start development environment with Docker
docker compose up

# Run Django migrations (basic example)
docker compose run --rm django python examples/basic/manage.py migrate

# Custom example (port 8001, separate Compose profile)
docker compose --profile custom up custom-example
```

### Testing
```bash
# Run tests with Docker
docker compose run --rm django python ./runtests.py
```

### Code Quality
```bash
# Format code with ruff
uv run invoke format

# Check formatting without applying changes
uv run invoke format --check

# Lint with ruff
uv run invoke lint

# Check types with ty
uv run invoke typecheck
```

### Build and Release
```bash
# Clean and build package
uv run invoke build

# Release to PyPI (includes clean + build)
uv run invoke release
```

The full release procedure is in the "Deploying" section of `CONTRIBUTING.rst`. `uv publish` needs a PyPI API token in `UV_PUBLISH_TOKEN`; PyPI rejects a username and password with a 403 response. Keep the token out of the conversation: the maintainer runs the publish step in their own terminal.

### Documentation
```bash
# Generate and open docs
uv run invoke docs

# Clean documentation build files
uv run invoke clean-docs
```

## Model Configuration

The package supports flexible model configuration:

### Using Abstract Models (Recommended for Customization)
```python
# settings.py
INSTALLED_APPS = [
    "django.contrib.gis",
    "django.contrib.postgres",  # Django 6 stops with `postgres.E005` without it
    "rest_framework",
    "rest_framework_gis",
    "location_api_core",  # `AbstractBaseLocation`, `Supplier`, `SupplierAlias`
    "your_app",
]

LOCATION_API_LOCATION_MODEL = "your_app.YourLocationModel"

# your_app/models.py
from location_api_core.models import AbstractBaseLocation

class YourLocationModel(AbstractBaseLocation):
    custom_field = models.CharField(max_length=100)
```

### Using Concrete Models (Quick Start)
```python
# settings.py
INSTALLED_APPS = [
    "django.contrib.gis",
    "django.contrib.postgres",  # Django 6 stops with `postgres.E005` without it
    "rest_framework",
    "rest_framework_gis",
    "location_api_core",
    "location_api",  # The concrete `Location` model, the views and the URLconfs
]
```

## API Endpoints

The package provides these main endpoints:
- `/api/location/` - CRUD operations for locations
- `/api/location/search/` - Search locations by name/supplier
- Geographic filtering via bounding box: `?in_bbox=min_lon,min_lat,max_lon,max_lat`

## Dependencies

- Python 3.9+
- Django 4.2+ 
- PostgreSQL with PostGIS extension
- Django REST Framework with GIS support
- Uses `uv` for dependency management
- Docker setup includes PostGIS database

## Testing Notes

- Tests use Django's test framework with custom settings in `tests/settings.py`
- Test database automatically configured with PostGIS
- Factory classes available in `tests/factories.py` for creating test data
- Test structure:
  - `tests/test_location_api_core/` - Tests for abstract base models and managers
  - `tests/test_location_api/` - Tests for concrete Location model, views, and serializers
- Run tests using docker compose run --rm django python ./runtests.py

## Git Commits

- Commit with the GitHub `noreply` address `907689+carlosfunk@users.noreply.github.com`. The repo-local `user.email` holds this address; set it again in a new clone.
- GitHub rejects a push that contains another address with `push declined due to email privacy restrictions`, because the account blocks pushes that expose a private email.
