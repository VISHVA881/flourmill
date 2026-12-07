from django import forms
from django.utils import timezone

from core.forms import DateInput


class PeriodForm(forms.Form):
    KINDS = [("sales", "Sales"), ("purchases", "Purchases"),
             ("production", "Production"), ("dues", "Customer dues")]
    report = forms.ChoiceField(choices=KINDS)
    start = forms.DateField(label="From", widget=DateInput())
    end = forms.DateField(label="To", widget=DateInput())

    @classmethod
    def from_request(cls, params):
        today = timezone.localdate()
        data = {"report": "sales", "start": today.replace(day=1), "end": today}
        data.update(params.dict())
        return cls(data)

    def clean(self):
        data = super().clean()
        if data.get("start") and data.get("end") and data["start"] > data["end"]:
            raise forms.ValidationError("'From' date must be before 'To' date.")
        return data
