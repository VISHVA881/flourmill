from django.urls import path

from . import views

urlpatterns = [
    path("", views.MaterialList.as_view(), name="material_list"),
    path("add/", views.MaterialAdd.as_view(), name="material_add"),
    path("<int:pk>/edit/", views.MaterialEdit.as_view(), name="material_edit"),
    path("suppliers/", views.SupplierList.as_view(), name="supplier_list"),
    path("suppliers/add/", views.SupplierAdd.as_view(), name="supplier_add"),
    path("suppliers/<int:pk>/edit/", views.SupplierEdit.as_view(), name="supplier_edit"),
    path("purchases/", views.PurchaseList.as_view(), name="purchase_list"),
    path("purchases/add/", views.PurchaseAdd.as_view(), name="purchase_add"),
]
