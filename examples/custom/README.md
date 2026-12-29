# Custom example: `location_api_core` with your own Location model

This example defines a Location model with two more fields. The model
inherits from `AbstractBaseLocation`. The example has its own serializer,
view and router. It includes `location_api.urls.search`, which searches the
model that `LOCATION_API_LOCATION_MODEL` names.

Use this example when `location_api.Location` does not have the fields that
you need. For the packaged model, see [`../basic/`](../basic/).

## Added fields

`myapp.CustomLocation` inherits from `AbstractBaseLocation` and adds two
fields:

- `notes`: text
- `external_id`: an indexed string, for the id of the location in another system

## Configuration

```python
# settings.py: `location_api_core` is installed, `location_api` is not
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

    # `AbstractBaseLocation.Meta` holds the index on `search_vector`.
    class Meta(AbstractBaseLocation.Meta):
        ordering = ("name",)
```

## Setup with Docker

The `custom-example` service is in the `custom` Compose profile. It uses port
8001, so it can run at the same time as `basic` on port 8000.

From the repository root:

```bash
# Apply the migrations. The migrations of `myapp` are in the repository.
docker compose run --rm -T custom-example python examples/custom/manage.py migrate

# Optional: create a user for the Django admin
docker compose run --rm -T custom-example python examples/custom/manage.py createsuperuser

# Run the dev server at http://localhost:8001
docker compose --profile custom up custom-example
```

## Setup with a local virtual environment

```bash
cd examples/custom
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export POSTGRES_DB=location_api
export POSTGRES_USER=location_api
export POSTGRES_PASSWORD=location_api
export POSTGRES_HOST=localhost

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Try it

- Admin: http://localhost:8001/admin/
- Location API: http://localhost:8001/api/location/
- Search: http://localhost:8001/api/location/search/?term=park

Each response has the `notes` and `external_id` fields with the base fields.
Send one request:

```bash
curl -s -X POST http://localhost:8001/api/location/ \
  -H 'Content-Type: application/json' \
  -d '{
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [-73.965, 40.782]},
        "properties": {"name": "Central Park", "notes": "iconic NYC park", "external_id": "cp-001"}
      }'
```
