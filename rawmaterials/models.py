from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

positive = MinValueValidator(Decimal("0.01"))
not_negative = MinValueValidator(Decimal("0"))


class Supplier(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)
    gstin = models.CharField("GSTIN", max_length=15, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class RawMaterial(models.Model):
    name = models.CharField(max_length=100, unique=True)
    stock_kg = models.DecimalField(max_digits=12, decimal_places=2, default=0, editable=False)
    reorder_level_kg = models.DecimalField(
        max_digits=12, decimal_places=2, default=500, validators=[not_negative])

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def is_low(self):
        return self.stock_kg <= self.reorder_level_kg


class Purchase(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)
    material = models.ForeignKey(RawMaterial, on_delete=models.PROTECT)
    date = models.DateField(default=timezone.localdate)
    quantity_kg = models.DecimalField(max_digits=12, decimal_places=2, validators=[positive])
    rate_per_kg = models.DecimalField(max_digits=10, decimal_places=2, validators=[positive])

    class Meta:
        ordering = ["-date", "-id"]

    @property
    def amount(self):
        return (self.quantity_kg * self.rate_per_kg).quantize(Decimal("0.01"))

    def __str__(self):
        return f"{self.material} from {self.supplier} on {self.date}"
