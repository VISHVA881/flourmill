from django.urls import path

from . import views

urlpatterns = [
    path("orders/", views.OrderList.as_view(), name="order_list"),
    path("orders/add/", views.order_add, name="order_add"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("orders/<int:pk>/bill/", views.order_bill, name="order_bill"),
    path("orders/<int:pk>/cancel/", views.order_cancel, name="order_cancel"),
    path("invoices/", views.InvoiceList.as_view(), name="invoice_list"),
    path("invoices/<int:pk>/", views.invoice_detail, name="invoice_detail"),
]
