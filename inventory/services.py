"""The only place where stock changes, so the ledger always matches the stock."""
from django.core.exceptions import ValidationError
from django.db import transaction

from products.models import Product
from rawmaterials.models import RawMaterial

from .models import StockMovement


@transaction.atomic
def move_stock(item, quantity, reason):
    """Add (or, if negative, remove) stock for a RawMaterial or a Product."""
    if isinstance(item, RawMaterial):
        model, field, link = RawMaterial, "stock_kg", "material"
    else:
        model, field, link = Product, "stock_packs", "product"

    locked = model.objects.select_for_update().get(pk=item.pk)
    new_balance = getattr(locked, field) + quantity
    if new_balance < 0:
        raise ValidationError(
            f"Not enough stock of {locked}: available {getattr(locked, field)}, "
            f"needed {-quantity}.")
    setattr(locked, field, new_balance)
    locked.save(update_fields=[field])
    setattr(item, field, new_balance)
    StockMovement.objects.create(
        quantity=quantity, balance=new_balance, reason=reason, **{link: locked})
