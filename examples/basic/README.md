# Basic Example — Concrete `location_api` App

This example shows the quickest path to using `django-location-api`: install
the concrete `location_api` app, wire up its URLs, and you have a full
Location CRUD + search API backed by PostGIS.

Use this example when you **don't** need to customise the `Location` model.
If you need extra fields on locations, see [`../custom/`](../custom/) instead.

## Requirements

- Python 3.9+
- PostgreSQL with the PostGIS extension
- GDAL / GEOS / PROJ installed system-wide (required by GeoDjango)

## Setup — Docker (recommended)

From the repository root:

```bash
# Migrate on the shared Postgres+PostGIS container
docker compose run --rm django python examples/basic/manage.py migrate

# (Optional) create an admin user for the Django admin
docker compose run --rm django python examples/basic/manage.py createsuperuser

# Run the dev server at http://localhost:8000
docker compose up django
```

## Setup — Local venv

If you prefer to run outside Docker you'll need PostgreSQL with PostGIS and
GDAL/GEOS/PROJ installed system-wide.

```bash
cd examples/basic
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Configure DB via env vars (defaults shown):
export POSTGRES_DB=location_api
export POSTGRES_USER=location_api
export POSTGRES_PASSWORD=location_api
export POSTGRES_HOST=localhost

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Try It

- Admin: http://localhost:8000/admin/
- Location API: http://localhost:8000/api/location/
- Search: http://localhost:8000/api/location/search/?term=park
- Bounding-box filter: `?in_bbox=min_lon,min_lat,max_lon,max_lat`

Quick smoke-test once the server is up:

```bash
curl -s http://localhost:8000/api/location/
# {"type":"FeatureCollection","features":[]}
```

## What's Installed

`INSTALLED_APPS` includes both `location_api_core` (abstract base models) and
`location_api` (the concrete `Location` model). `ROOT_URLCONF` includes
`location_api.urls` under `/api/`.
