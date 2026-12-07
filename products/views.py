from django.urls import reverse_lazy

from core.crud import AddView, EditView, TableView

from .models import Product

FIELDS = ["name", "pack_size_kg", "price", "gst_percent", "reorder_level"]


class ProductList(TableView):
    model = Product
    title = "Products"
    columns = [("Name", "name"), ("Pack (kg)", "pack_size_kg"), ("Price (₹)", "price"),
               ("GST %", "gst_percent"), ("Stock (packs)", "stock_packs")]
    add_url, edit_url, search_field = "product_add", "product_edit", "name"


class ProductAdd(AddView):
    model = Product
    fields = FIELDS
    title = "Add product"
    success_url = reverse_lazy("product_list")


class ProductEdit(EditView):
    model = Product
    fields = FIELDS
    title = "Edit product"
    success_url = reverse_lazy("product_list")
