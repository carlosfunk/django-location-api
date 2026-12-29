# Examples

Two Django projects that you can run. Each shows one way to use
`django-location-api`.

| Example | Use when | Apps installed |
|---------|----------|----------------|
| [`basic/`](./basic/) | The packaged `Location` model and its API are sufficient. | `location_api_core`, `location_api` |
| [`custom/`](./custom/) | The Location model needs more fields. The model inherits from `AbstractBaseLocation`, and `LOCATION_API_LOCATION_MODEL` names it. | `location_api_core`, your app |

Both examples need a PostgreSQL database with the PostGIS extension. The
Docker Compose setup of the repository provides one. The `README.md` of each
example has the full commands.

## Run with Docker

```bash
# Basic example on port 8000
docker compose run --rm django python examples/basic/manage.py migrate
docker compose up django

# Custom example on port 8001 (separate profile)
docker compose run --rm -T custom-example python examples/custom/manage.py migrate
docker compose --profile custom up custom-example
```

Both services use the `postgres` Compose service. They use different tables,
so both can run at the same time against one database.

## Test

Each example has one test that writes a location and reads it through the
API. CI runs the two tests.

```bash
docker compose run --rm django python examples/basic/manage.py test basic
docker compose run --rm -T custom-example python examples/custom/manage.py test myapp
```
