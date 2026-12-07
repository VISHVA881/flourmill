from django.core.exceptions import ValidationError
from django.db import transaction

from inventory.services import move_stock

from .models import Invoice, Order


@transaction.atomic
def generate_invoice(order, date=None):
    """Bill a pending order and take the packs out of stock (all or nothing)."""
    order = Order.objects.select_for_update().get(pk=order.pk)
    if order.status != Order.PENDING:
        raise ValidationError("Only pending orders can be billed.")
    items = list(order.items.select_related("product"))
    if not items:
        raise ValidationError("This order has no items.")
    extra = {"date": date} if date else {}
    invoice = Invoice.objects.create(order=order, **order.totals(), **extra)
    for item in items:
        move_stock(item.product, -item.packs, f"Sale, invoice {invoice.number}")
    order.status = Order.BILLED
    order.save(update_fields=["status"])
    return invoice
