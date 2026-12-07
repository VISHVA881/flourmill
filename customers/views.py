from django.urls import reverse_lazy
from django.views.generic import DetailView

from core.crud import AddView, EditView, TableView

from .models import Customer


class CustomerList(TableView):
    model = Customer
    title = "Customers"
    columns = [("Name", "name"), ("Phone", "phone"), ("Email", "email")]
    add_url, edit_url = "customer_add", "customer_edit"
    detail_url, search_field = "customer_detail", "name"


class CustomerAdd(AddView):
    model = Customer
    fields = "__all__"
    title = "Add customer"
    success_url = reverse_lazy("customer_list")


class CustomerEdit(EditView):
    model = Customer
    fields = "__all__"
    title = "Edit customer"
    success_url = reverse_lazy("customer_list")


class CustomerDetail(DetailView):
    model = Customer
    template_name = "customers/detail.html"
