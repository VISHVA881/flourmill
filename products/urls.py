from django.urls import path

from . import views

urlpatterns = [
    path("", views.ProductList.as_view(), name="product_list"),
    path("add/", views.ProductAdd.as_view(), name="product_add"),
    path("<int:pk>/edit/", views.ProductEdit.as_view(), name="product_edit"),
]
