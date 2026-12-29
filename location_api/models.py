from location_api_core.models import AbstractBaseLocation, Supplier, SupplierAlias


class Location(AbstractBaseLocation):
    """Concrete Location model for users who want to use it directly"""

    # `AbstractBaseLocation.Meta` holds the index on `search_vector`.
    class Meta(AbstractBaseLocation.Meta):
        ordering = ("name",)


# Re-export core models for convenience
__all__ = ["Location", "Supplier", "SupplierAlias"]
