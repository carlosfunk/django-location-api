# Custom Example — `location_api_core` + Your Own Location Model

This example shows how to use `django-location-api`'s abstract base
(`AbstractBaseLocation`) to define your own `Location` model with extra
fields, while still using the package's URL and serializer patterns.

Use this example when the stock `location_api.Location` model doesn't have
all the fields you need. For the drop-in, no-customisation path see
[`../basic/`](../basic/).

## What This Example Adds

`myapp.CustomLocation` inherits from `AbstractBaseLocation` and adds two
fields:

- `notes` — free-form text
- `external_id` — indexed string for cross-system references

## Key Wiring

```python
# settings.py — only location_api_core installed (NOT location_api)
INSTALLED_APPS = [
    ...,
    "location_api_core",
    "myapp",
]

LOCATION_API_LOCATION_MODEL = "myapp.CustomLocation"
```

```python
# myapp/models.py
from location_api_core.models import AbstractBaseLocation

class CustomLocation(AbstractBaseLocation):
    notes = models.TextField(blank=True, default="")
    external_id = models.CharField(max_length=64, blank=True, default="")
```

## Setup — Docker (recommended)

The `custom-example` service is defined behind the `custom` Compose profile
and runs on port **8001** so it can run alongside `basic` on 8000.

From the repository root:

```bash
# Generate and apply migrations for the CustomLocation model
docker compose run --rm -T custom-example python examples/custom/manage.py makemigrations myapp
docker compose run --rm -T custom-example python examples/custom/manage.py migrate

# (Optional) create an admin user
docker compose run --rm -T custom-example python examples/custom/manage.py createsuperuser

# Run the dev server at http://localhost:8001
docker compose --profile custom up custom-example
```

## Setup — Local venv

```bash
cd examples/custom
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export POSTGRES_DB=location_api
export POSTGRES_USER=location_api
export POSTGRES_PASSWORD=location_api
export POSTGRES_HOST=localhost

python manage.py makemigrations myapp
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Try It

- Admin: http://localhost:8001/admin/
- Location API: http://localhost:8001/api/location/

The `notes` and `external_id` fields should appear on the serialized
responses alongside the base fields. Quick smoke test:

```bash
curl -s -X POST http://localhost:8001/api/location/ \
  -H 'Content-Type: application/json' \
  -d '{
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [-73.965, 40.782]},
        "properties": {"name": "Central Park", "notes": "iconic NYC park", "external_id": "cp-001"}
      }'
```
