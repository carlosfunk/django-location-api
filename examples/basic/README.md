# Basic example: the `location_api` app

This example installs the `location_api` app and includes its URLconfs. The
result is an API that creates, reads, changes, deletes and searches locations
in a PostGIS database.

Use this example when the packaged `Location` model is sufficient. For more
fields on a location, see [`../custom/`](../custom/).

## Requirements

- Python 3.9+
- PostgreSQL with the PostGIS extension
- The GDAL, GEOS and PROJ libraries, which GeoDjango loads

## Setup with Docker

From the repository root:

```bash
# Create the tables in the PostGIS container
docker compose run --rm django python examples/basic/manage.py migrate

# Optional: create a user for the Django admin
docker compose run --rm django python examples/basic/manage.py createsuperuser

# Run the dev server at http://localhost:8000
docker compose up django
```

## Setup with a local virtual environment

This setup needs PostgreSQL with PostGIS and the GDAL, GEOS and PROJ libraries
on your computer.

```bash
cd examples/basic
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Database settings. These values are the defaults.
export POSTGRES_DB=location_api
export POSTGRES_USER=location_api
export POSTGRES_PASSWORD=location_api
export POSTGRES_HOST=localhost

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Try it

- Admin: http://localhost:8000/admin/
- Location API: http://localhost:8000/api/location/
- Search: http://localhost:8000/api/location/search/?term=park
- Bounding-box filter: `?in_bbox=min_lon,min_lat,max_lon,max_lat`

Send one request when the server runs:

```bash
curl -s http://localhost:8000/api/location/
# {"type":"FeatureCollection","features":[]}
```

## Configuration

`INSTALLED_APPS` has `location_api_core` (the abstract model and the supplier
models) and `location_api` (the `Location` model). `basic/urls.py` includes
`location_api.urls.search` under `/api/location/` and `location_api.urls`
under `/api/`.
