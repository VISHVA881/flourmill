from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render

from products.models import Product
from rawmaterials.models import RawMaterial

from .forms import AdjustmentForm
from .models import StockMovement
from .services import move_stock


def overview(request):
    return render(request, "inventory/overview.html", {
        "materials": RawMaterial.objects.all(),
        "products": Product.objects.all(),
        "movements": StockMovement.objects.select_related("material", "product")[:50],
    })


def adjust(request):
    form = AdjustmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        item = data["material"] or data["product"]
        quantity = data["quantity"] if data["material"] else int(data["quantity"])
        try:
            move_stock(item, quantity, f"Adjustment: {data['reason']}")
        except ValidationError as error:
            form.add_error(None, error)
        else:
            messages.success(request, "Stock adjusted.")
            return redirect("inventory")
    return render(request, "form.html", {"title": "Adjust stock", "form": form})
