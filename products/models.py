from django.db import models

from rawmaterials.models import not_negative, positive


class Product(models.Model):
    name = models.CharField(max_length=100)
    pack_size_kg = models.DecimalField(max_digits=6, decimal_places=2, validators=[positive])
    price = models.DecimalField("price per pack", max_digits=10, decimal_places=2,
                                validators=[positive])
    gst_percent = models.DecimalField("GST %", max_digits=4, decimal_places=2, default=5,
                                      validators=[not_negative])
    stock_packs = models.PositiveIntegerField(default=0, editable=False)
    reorder_level = models.PositiveIntegerField("reorder level (packs)", default=20)

    class Meta:
        ordering = ["name", "pack_size_kg"]
        constraints = [models.UniqueConstraint(
            fields=["name", "pack_size_kg"], name="unique_product_pack")]

    def __str__(self):
        return f"{self.name} {self.pack_size_kg.normalize():f} kg"

    @property
    def is_low(self):
        return self.stock_packs <= self.reorder_level
