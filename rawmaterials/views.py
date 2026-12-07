from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse_lazy

from core.crud import AddView, EditView, TableView
from inventory.services import move_stock

from .forms import PurchaseForm
from .models import Purchase, RawMaterial, Supplier


class MaterialList(TableView):
    model = RawMaterial
    title = "Raw materials"
    columns = [("Name", "name"), ("Stock (kg)", "stock_kg"),
               ("Reorder level (kg)", "reorder_level_kg")]
    add_url, edit_url, search_field = "material_add", "material_edit", "name"


class MaterialAdd(AddView):
    model = RawMaterial
    fields = ["name", "reorder_level_kg"]
    title = "Add raw material"
    success_url = reverse_lazy("material_list")


class MaterialEdit(EditView):
    model = RawMaterial
    fields = ["name", "reorder_level_kg"]
    title = "Edit raw material"
    success_url = reverse_lazy("material_list")


class SupplierList(TableView):
    model = Supplier
    title = "Suppliers"
    columns = [("Name", "name"), ("Phone", "phone"), ("GSTIN", "gstin")]
    add_url, edit_url, search_field = "supplier_add", "supplier_edit", "name"


class SupplierAdd(AddView):
    model = Supplier
    fields = "__all__"
    title = "Add supplier"
    success_url = reverse_lazy("supplier_list")


class SupplierEdit(EditView):
    model = Supplier
    fields = "__all__"
    title = "Edit supplier"
    success_url = reverse_lazy("supplier_list")


class PurchaseList(TableView):
    queryset = Purchase.objects.select_related("supplier", "material")
    title = "Purchases"
    columns = [("Date", "date"), ("Supplier", "supplier"), ("Material", "material"),
               ("Qty (kg)", "quantity_kg"), ("Rate (₹/kg)", "rate_per_kg"),
               ("Amount (₹)", "amount")]
    add_url, add_label = "purchase_add", "Record purchase"
    search_field = "supplier__name"


class PurchaseAdd(AddView):
    form_class = PurchaseForm
    title = "Record purchase"
    success_url = reverse_lazy("purchase_list")

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save()
        move_stock(self.object.material, self.object.quantity_kg,
                   f"Purchase from {self.object.supplier}")
        messages.success(self.request, "Purchase recorded and stock updated.")
        return redirect(self.success_url)
