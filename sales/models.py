from decimal import ROUND_HALF_UP, Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from customers.models import Customer
from products.models import Product
from rawmaterials.models import not_negative, positive


def money(value):
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class Order(models.Model):
    PENDING, BILLED, CANCELLED = "pending", "billed", "cancelled"
    STATUS = [(PENDING, "Pending"), (BILLED, "Billed"), (CANCELLED, "Cancelled")]

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    date = models.DateField(default=timezone.localdate)
    discount_percent = models.DecimalField(
        "discount %", max_digits=5, decimal_places=2, default=0,
        validators=[not_negative, MaxValueValidator(100)])
    status = models.CharField(max_length=10, choices=STATUS, default=PENDING, editable=False)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"Order #{self.pk}"

    def totals(self):
        subtotal = discount = gst = Decimal("0")
        for item in self.items.all():
            line = item.unit_price * item.packs
            off = money(line * self.discount_percent / 100)
            subtotal += line
            discount += off
            gst += money((line - off) * item.gst_percent / 100)
        return {"subtotal": money(subtotal), "discount": money(discount),
                "gst": money(gst), "total": money(subtotal - discount + gst)}


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    packs = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    # Copied from the product so later price changes do not alter old orders.
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    gst_percent = models.DecimalField(max_digits=4, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        if self.unit_price is None:
            self.unit_price = self.product.price
            self.gst_percent = self.product.gst_percent
        super().save(*args, **kwargs)

    @property
    def amount(self):
        return money(self.unit_price * self.packs)


class Invoice(models.Model):
    order = models.OneToOneField(Order, on_delete=models.PROTECT, related_name="invoice")
    date = models.DateField(default=timezone.localdate)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    discount = models.DecimalField(max_digits=12, decimal_places=2)
    gst = models.DecimalField(max_digits=12, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return self.number

    @property
    def number(self):
        return f"AEFM-{self.pk:05d}"

    @property
    def paid(self):
        return sum((p.amount for p in self.payments.all()), Decimal("0"))

    @property
    def balance(self):
        return self.total - self.paid


class Payment(models.Model):
    MODES = [("cash", "Cash"), ("upi", "UPI"), ("bank", "Bank transfer"), ("cheque", "Cheque")]

    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name="payments")
    date = models.DateField(default=timezone.localdate)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[positive])
    mode = models.CharField(max_length=10, choices=MODES, default="cash")
