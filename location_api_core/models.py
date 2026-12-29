import re

from django.contrib.gis.db import models
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVectorField
from django.template.defaultfilters import slugify
from django.urls import reverse


class ActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(archived=False)


class SupplierManager(models.Manager):
    def identify(self, string):
        for supplier in Supplier.objects.all():
            # A name is plain text. Its source can be public data, such as OpenStreetMap.
            name = re.escape(supplier.name)
            if re.match(name, string, flags=re.I):
                return supplier
            if re.search(name, string, flags=re.I):
                return supplier
            for alias in supplier.supplieralias_set.all():
                try:
                    if re.search(alias.regex, string, flags=re.I):
                        return supplier
                except re.error:
                    # An alias is a regular expression. One bad alias must not stop the caller.
                    continue


class Supplier(models.Model):
    objects = SupplierManager()
    name = models.CharField(max_length=255, blank=False, null=False, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("name",)


class SupplierAlias(models.Model):
    regex = models.CharField(max_length=255, blank=False, null=False)
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)

    def __str__(self):
        return self.regex

    class Meta:
        verbose_name_plural = "Supplier alias's"
        ordering = ("supplier",)


class AbstractBaseLocation(models.Model):
    """Abstract base model for locations that can be inherited by other apps"""

    supplier = models.ForeignKey(
        Supplier,
        null=True,
        related_name="%(class)s_locations",
        on_delete=models.CASCADE,
    )

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    name = models.CharField(max_length=255, blank=False, null=False)
    slug = models.SlugField(editable=False)

    point = models.PointField()
    country_code = models.CharField(max_length=3, blank=True)
    gisprecision = models.CharField(max_length=255, blank=True)

    attributes = models.JSONField(blank=True, null=True, default=dict)
    archived = models.BooleanField(default=False)

    # Maintained by a Postgres trigger (see location_api_core.signals) so
    # attribute-value matches stay GIN-indexed even on bulk writes that
    # bypass Django's ORM.
    search_vector = SearchVectorField(null=True, editable=False)

    objects = ActiveManager()
    objects_with_archived = models.Manager()

    def __str__(self):
        return self.name

    class Meta:
        abstract = True
        ordering = ("name",)
        indexes = [
            GinIndex(fields=["search_vector"], name="%(class)s_search_gin"),
        ]

    def get_absolute_url(self):
        return reverse("location-detail", kwargs={"pk": self.id})

    def save(self, *args, **kwargs):
        slug_parts = []
        if self.name:
            slug_parts.append(self.name)

        if self.supplier:
            if self.supplier.name not in slug_parts:
                slug_parts.append(self.supplier.name)
        self.slug = slugify(" ".join(slug_parts)[:50])
        super().save(*args, **kwargs)

    def archive(self):
        """Archive this location"""
        self.archived = True
        self.save(update_fields=["archived"])
