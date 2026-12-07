from django import forms

from core.forms import DateInput

from .models import Purchase


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = ["date", "supplier", "material", "quantity_kg", "rate_per_kg"]
        widgets = {"date": DateInput()}
