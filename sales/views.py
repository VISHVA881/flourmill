from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.crud import TableView

from .forms import ItemFormSet, OrderForm, PaymentForm
from .models import Invoice, Order
from .services import generate_invoice


class OrderList(TableView):
    queryset = Order.objects.select_related("customer")
    title = "Customer orders"
    columns = [("Order", "pk"), ("Date", "date"), ("Customer", "customer"),
               ("Status", "get_status_display")]
    add_url, add_label = "order_add", "New order"
    detail_url, search_field = "order_detail", "customer__name"


class InvoiceList(TableView):
    queryset = Invoice.objects.select_related("order__customer").prefetch_related("payments")
    title = "Invoices"
    columns = [("Invoice", "number"), ("Date", "date"), ("Order", "order"),
               ("Total (₹)", "total"), ("Balance (₹)", "balance")]
    detail_url, search_field = "invoice_detail", "order__customer__name"


def order_add(request):
    form = OrderForm(request.POST or None)
    formset = ItemFormSet(request.POST or None)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        with transaction.atomic():
            order = form.save()
            formset.instance = order
            formset.save()
        messages.success(request, "Order created.")
        return redirect("order_detail", pk=order.pk)
    return render(request, "formset.html", {
        "title": "New order", "form": form, "formset": formset, "lines_title": "Items"})


def order_detail(request, pk):
    order = get_object_or_404(Order.objects.select_related("customer"), pk=pk)
    return render(request, "sales/order.html", {"order": order, "totals": order.totals()})


@require_POST
def order_bill(request, pk):
    order = get_object_or_404(Order, pk=pk)
    try:
        invoice = generate_invoice(order)
    except ValidationError as error:
        messages.error(request, " ".join(error.messages))
        return redirect("order_detail", pk=pk)
    messages.success(request, f"Invoice {invoice.number} created.")
    return redirect("invoice_detail", pk=invoice.pk)


@require_POST
def order_cancel(request, pk):
    if Order.objects.filter(pk=pk, status=Order.PENDING).update(status=Order.CANCELLED):
        messages.success(request, "Order cancelled.")
    return redirect("order_detail", pk=pk)


def invoice_detail(request, pk):
    with transaction.atomic():
        queryset = Invoice.objects.all()
        if request.method == "POST":
            queryset = queryset.select_for_update()
        invoice = get_object_or_404(queryset, pk=pk)
        form = PaymentForm(request.POST or None, invoice=invoice)
        if request.method == "POST" and form.is_valid():
            form.instance.invoice = invoice
            form.save()
            messages.success(request, "Payment recorded.")
            return redirect("invoice_detail", pk=pk)
    return render(request, "sales/invoice.html", {"invoice": invoice, "form": form})
