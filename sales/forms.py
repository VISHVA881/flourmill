from django import forms

from core.forms import DateInput

from .models import Order, OrderItem, Payment


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["date", "customer", "discount_percent"]
        widgets = {"date": DateInput()}


ItemFormSet = forms.inlineformset_factory(
    Order, OrderItem, fields=["product", "packs"], extra=4, min_num=1,
    validate_min=True, can_delete=False)


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["date", "amount", "mode"]
        widgets = {"date": DateInput()}

    def __init__(self, *args, invoice, **kwargs):
        super().__init__(*args, **kwargs)
        self.invoice = invoice

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount > self.invoice.balance:
            raise forms.ValidationError(f"Only ₹{self.invoice.balance} is due.")
        return amount
