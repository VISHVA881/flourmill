from django import forms

from products.models import Product
from rawmaterials.models import RawMaterial


class AdjustmentForm(forms.Form):
    material = forms.ModelChoiceField(RawMaterial.objects.all(), required=False)
    product = forms.ModelChoiceField(Product.objects.all(), required=False)
    quantity = forms.DecimalField(
        max_digits=12, decimal_places=2,
        help_text="Positive adds stock, negative removes it (kg or packs).")
    reason = forms.CharField(max_length=150)

    def clean(self):
        data = super().clean()
        if bool(data.get("material")) == bool(data.get("product")):
            raise forms.ValidationError("Choose either a raw material or a product.")
        quantity = data.get("quantity")
        if quantity == 0:
            self.add_error("quantity", "Quantity cannot be zero.")
        if data.get("product") and quantity is not None and quantity != int(quantity):
            self.add_error("quantity", "Packs must be a whole number.")
        return data
