from django.db import transaction

from inventory.services import move_stock


@transaction.atomic
def record_batch(batch, outputs):
    """Save a batch, use up raw material and add the finished packs."""
    batch.save()
    move_stock(batch.material, -batch.input_kg, f"Used in batch #{batch.pk}")
    for output in outputs:
        output.batch = batch
        output.save()
        move_stock(output.product, output.packs, f"Produced in batch #{batch.pk}")
    return batch
