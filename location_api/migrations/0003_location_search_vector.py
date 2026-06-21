import django.contrib.postgres.indexes
import django.contrib.postgres.search
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("location_api", "0002_location_archived"),
    ]

    operations = [
        migrations.AddField(
            model_name="location",
            name="search_vector",
            field=django.contrib.postgres.search.SearchVectorField(
                editable=False, null=True
            ),
        ),
        migrations.AddIndex(
            model_name="location",
            index=django.contrib.postgres.indexes.GinIndex(
                fields=["search_vector"], name="location_search_gin"
            ),
        ),
    ]
