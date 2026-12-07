from django.db import models

from products.models import Product
from rawmaterials.models import RawMaterial


class StockMovement(models.Model):
    """One line in the stock ledger. Positive = stock in, negative = stock out."""

    created_at = models.DateTimeField(auto_now_add=True)
    material = models.ForeignKey(RawMaterial, null=True, blank=True, on_delete=models.PROTECT)
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    balance = models.DecimalField(max_digits=12, decimal_places=2)
    reason = models.CharField(max_length=200)

    class Meta:
        ordering = ["-id"]

    @property
    def item(self):
        return self.material or self.product

    @property
    def unit(self):
        return "kg" if self.material_id else "packs"
