from decimal import Decimal

from django import forms

from core.forms import DateInput

from .models import ProductionBatch, ProductionOutput


class BatchForm(forms.ModelForm):
    class Meta:
        model = ProductionBatch
        fields = ["date", "material", "input_kg", "notes"]
        widgets = {"date": DateInput()}


class BaseOutputFormSet(forms.BaseInlineFormSet):
    def output_kg(self):
        return sum((f.cleaned_data["product"].pack_size_kg * f.cleaned_data["packs"]
                    for f in self.forms if f.cleaned_data.get("product")
                    and f.cleaned_data.get("packs")), Decimal("0"))


OutputFormSet = forms.inlineformset_factory(
    ProductionBatch, ProductionOutput, formset=BaseOutputFormSet,
    fields=["product", "packs"], extra=4, min_num=1, validate_min=True, can_delete=False)
