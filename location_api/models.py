from location_api_core.models import AbstractBaseLocation, Supplier, SupplierAlias


class Location(AbstractBaseLocation):
    """Concrete Location model for users who want to use it directly"""

    class Meta:
        ordering = ("name",)


# Re-export core models for convenience
__all__ = ['Location', 'Supplier', 'SupplierAlias']
