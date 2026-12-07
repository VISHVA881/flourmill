from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render

from core.crud import TableView

from .forms import BatchForm, OutputFormSet
from .models import ProductionBatch
from .services import record_batch


class BatchList(TableView):
    queryset = ProductionBatch.objects.select_related("material").prefetch_related(
        "outputs__product")
    title = "Production batches"
    columns = [("Date", "date"), ("Material", "material"), ("Input (kg)", "input_kg"),
               ("Output (kg)", "output_kg"), ("Wastage (kg)", "wastage_kg"),
               ("Yield %", "yield_percent")]
    add_url, add_label = "batch_add", "Record batch"
    search_field = "material__name"


def batch_add(request):
    form = BatchForm(request.POST or None)
    formset = OutputFormSet(request.POST or None)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        if formset.output_kg() > form.cleaned_data["input_kg"]:
            form.add_error(None, "Output weight cannot be more than the raw material used.")
        else:
            try:
                record_batch(form.save(commit=False), formset.save(commit=False))
            except ValidationError as error:
                form.add_error(None, error)
            else:
                messages.success(request, "Batch recorded and stock updated.")
                return redirect("batch_list")
    return render(request, "formset.html", {
        "title": "Record production batch", "form": form, "formset": formset,
        "lines_title": "Finished packs produced"})
