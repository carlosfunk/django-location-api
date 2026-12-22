"""Post-migrate hook that keeps every concrete ``AbstractBaseLocation``
subclass's ``search_vector`` column populated via a Postgres trigger.

The field and its GIN index are declared on the abstract model, so each
consumer's ``makemigrations`` emits the column + index automatically. The
trigger itself cannot live in an abstract-model migration (it targets a
concrete table), so we install it from ``post_migrate``, once per concrete
subclass, idempotently.
"""

from django.apps import apps
from django.db import connection

# Single source of truth for the tsvector expression. ``{name}`` /
# ``{attrs}`` are substituted per call-site: ``NEW.name`` / ``NEW.attributes``
# inside the trigger, bare column names in the backfill UPDATE.
TSVECTOR_EXPR = (
    "setweight(to_tsvector('simple', coalesce({name}, '')), 'A') || "
    "setweight("
    "jsonb_to_tsvector('simple', coalesce({attrs}, '{{}}'::jsonb), "
    "'[\"string\", \"numeric\"]'), 'B')"
)

TRIGGER_FUNCTION_SQL = f"""
CREATE OR REPLACE FUNCTION location_api_core_search_vector_update()
RETURNS trigger AS $$
BEGIN
    NEW.search_vector := {TSVECTOR_EXPR.format(name="NEW.name", attrs="NEW.attributes")};
    RETURN NEW;
END
$$ LANGUAGE plpgsql;
"""

# Formatted once only: the result holds a literal ``'{}'::jsonb``, so it must
# not pass through a second ``str.format``.
BACKFILL_EXPR = TSVECTOR_EXPR.format(name="name", attrs="attributes")


def _concrete_location_models():
    from .models import AbstractBaseLocation

    for model in apps.get_models():
        if model._meta.abstract:
            continue
        if not issubclass(model, AbstractBaseLocation):
            continue
        yield model


def install_search_triggers(sender, app_config=None, using=None, **kwargs):
    """Install (or refresh) the search_vector trigger on every concrete
    ``AbstractBaseLocation`` subclass, then backfill any NULL vectors.

    Idempotent: ``CREATE OR REPLACE FUNCTION``, ``DROP TRIGGER IF EXISTS``,
    and a cheap pre-check before the backfill make this safe — and cheap —
    to run on every migrate.
    """
    quote = connection.ops.quote_name
    db_table_name = lambda m: m._meta.db_table  # noqa: E731
    with connection.cursor() as cur:
        cur.execute(TRIGGER_FUNCTION_SQL)
        for model in _concrete_location_models():
            raw_table = db_table_name(model)
            table = quote(raw_table)

            # ``to_regclass`` gives NULL for a table that no migration has created yet.
            cur.execute(
                "SELECT t.oid IS NOT NULL, EXISTS("
                "SELECT 1 FROM pg_attribute a WHERE a.attrelid = t.oid "
                "AND a.attname = 'search_vector' AND NOT a.attisdropped) "
                "FROM (SELECT to_regclass(%s) AS oid) t;",
                [table],
            )
            table_exists, has_search_vector = cur.fetchone()
            if not table_exists:
                continue

            ins_trg = quote(f"{raw_table}_search_vector_ins_trg")
            upd_trg = quote(f"{raw_table}_search_vector_upd_trg")

            cur.execute(f"DROP TRIGGER IF EXISTS {ins_trg} ON {table};")
            cur.execute(f"DROP TRIGGER IF EXISTS {upd_trg} ON {table};")
            # Drop the pre-split trigger name from earlier package versions.
            cur.execute(f'DROP TRIGGER IF EXISTS "{raw_table}_search_vector_trg" ON {table};')

            # The trigger function writes ``NEW.search_vector``. A table without the
            # column (consumer migration not applied yet, or reversed) must have no
            # trigger, or every INSERT on it fails.
            if not has_search_vector:
                continue

            cur.execute(
                f"CREATE TRIGGER {ins_trg} "
                f"BEFORE INSERT ON {table} "
                f"FOR EACH ROW "
                f"EXECUTE FUNCTION location_api_core_search_vector_update();"
            )
            # Skip recomputing the vector when Django's default save()
            # rewrites every column but name/attributes didn't change.
            cur.execute(
                f"CREATE TRIGGER {upd_trg} "
                f"BEFORE UPDATE OF name, attributes ON {table} "
                f"FOR EACH ROW "
                f"WHEN (OLD.name IS DISTINCT FROM NEW.name "
                f"OR OLD.attributes IS DISTINCT FROM NEW.attributes) "
                f"EXECUTE FUNCTION location_api_core_search_vector_update();"
            )

            # Skip the full table scan on warm DBs (no NULL rows → no-op).
            cur.execute(f"SELECT EXISTS(SELECT 1 FROM {table} WHERE search_vector IS NULL);")
            if cur.fetchone()[0]:
                cur.execute(f"UPDATE {table} SET search_vector = {BACKFILL_EXPR} WHERE search_vector IS NULL;")
