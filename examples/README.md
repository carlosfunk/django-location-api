# Examples

Two runnable Django projects demonstrating the two ways to consume
`django-location-api`.

| Example | Use when | Apps installed |
|---------|----------|----------------|
| [`basic/`](./basic/) | You want the drop-in concrete `Location` model and CRUD/search/bbox API without customising anything. | `location_api_core`, `location_api` |
| [`custom/`](./custom/) | You need extra fields on the Location model. Inherits from `AbstractBaseLocation` and wires up via `LOCATION_API_LOCATION_MODEL`. | `location_api_core`, your app |

Both examples expect a PostgreSQL database with the PostGIS extension
installed. The repository ships a Docker Compose setup that provides this
for you — see each example's `README.md` for the exact commands, or the
TL;DR below.

## TL;DR (Docker)

```bash
# Basic example on port 8000
docker compose run --rm django python examples/basic/manage.py migrate
docker compose up django

# Custom example on port 8001 (separate profile)
docker compose run --rm -T custom-example python examples/custom/manage.py makemigrations myapp
docker compose run --rm -T custom-example python examples/custom/manage.py migrate
docker compose --profile custom up custom-example
```

Both services share the `postgres` Compose service, so you can run them
simultaneously against the same database (they use different tables).
