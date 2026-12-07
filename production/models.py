from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from products.models import Product
from rawmaterials.models import RawMaterial, positive


class ProductionBatch(models.Model):
    date = models.DateField(default=timezone.localdate)
    material = models.ForeignKey(RawMaterial, on_delete=models.PROTECT)
    input_kg = models.DecimalField("raw material used (kg)", max_digits=12,
                                   decimal_places=2, validators=[positive])
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"Batch #{self.pk}"

    @property
    def output_kg(self):
        return sum((o.weight_kg for o in self.outputs.all()), Decimal("0"))

    @property
    def wastage_kg(self):
        return self.input_kg - self.output_kg

    @property
    def yield_percent(self):
        return (self.output_kg * 100 / self.input_kg).quantize(Decimal("0.1"))


class ProductionOutput(models.Model):
    batch = models.ForeignKey(ProductionBatch, on_delete=models.CASCADE, related_name="outputs")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    packs = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    @property
    def weight_kg(self):
        return self.product.pack_size_kg * self.packs
