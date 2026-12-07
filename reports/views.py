import csv

from django.http import HttpResponse
from django.shortcuts import render

from production.models import ProductionBatch
from rawmaterials.models import Purchase
from sales.models import Invoice

from .forms import PeriodForm


def build_report(kind, start, end):
    """Return (headings, rows, summary) for the chosen report."""
    period = (start, end)
    if kind == "purchases":
        items = list(Purchase.objects.filter(date__range=period)
                     .select_related("supplier", "material"))
        return (["Date", "Supplier", "Material", "Qty (kg)", "Amount (₹)"],
                [[p.date, p.supplier.name, p.material.name, p.quantity_kg, p.amount]
                 for p in items],
                f"Total purchases: ₹{sum(p.amount for p in items)}")
    if kind == "production":
        items = list(ProductionBatch.objects.filter(date__range=period)
                     .select_related("material").prefetch_related("outputs__product"))
        return (["Date", "Batch", "Material", "Input (kg)", "Output (kg)", "Yield %"],
                [[b.date, b.pk, b.material.name, b.input_kg, b.output_kg, b.yield_percent]
                 for b in items],
                f"Total output: {sum(b.output_kg for b in items)} kg")

    invoices = (Invoice.objects.select_related("order__customer")
                .prefetch_related("payments"))
    if kind == "dues":
        # Dues are as on the "To" date, including older unpaid invoices.
        rows = []
        for i in invoices.filter(date__lte=end):
            paid = sum(p.amount for p in i.payments.all() if p.date <= end)
            if i.total > paid:
                rows.append([i.date, i.number, i.order.customer.name,
                             i.total, i.total - paid])
        return (["Date", "Invoice", "Customer", "Total (₹)", "Due (₹)"], rows,
                f"Total due as on {end:%d %b %Y}: ₹{sum(r[4] for r in rows)}")

    items = list(invoices.filter(date__range=period))
    return (["Date", "Invoice", "Customer", "GST (₹)", "Total (₹)"],
            [[i.date, i.number, i.order.customer.name, i.gst, i.total] for i in items],
            f"Total sales: ₹{sum(i.total for i in items)} "
            f"(GST ₹{sum(i.gst for i in items)})")


def safe_cell(value):
    """Stop spreadsheet apps from running text cells as formulas."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def index(request):
    form = PeriodForm.from_request(request.GET)
    context = {"form": form}
    if form.is_valid():
        data = form.cleaned_data
        headings, rows, summary = build_report(data["report"], data["start"], data["end"])
        if request.GET.get("export") == "csv":
            response = HttpResponse(content_type="text/csv; charset=utf-8")
            response["Content-Disposition"] = (
                f'attachment; filename="{data["report"]}_{data["end"]}.csv"')
            response.write("﻿")  # lets Excel read the ₹ symbol
            writer = csv.writer(response)
            writer.writerow(headings)
            writer.writerows([[safe_cell(c) for c in row] for row in rows])
            return response
        query = request.GET.copy()
        query.update({k: str(data[k]) for k in ("report", "start", "end")
                      if k not in query})
        query["export"] = "csv"
        context.update(headings=headings, rows=rows, summary=summary,
                       csv_query=query.urlencode())
    return render(request, "reports/index.html", context)
