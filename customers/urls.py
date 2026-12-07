from django.urls import path

from . import views

urlpatterns = [
    path("", views.CustomerList.as_view(), name="customer_list"),
    path("add/", views.CustomerAdd.as_view(), name="customer_add"),
    path("<int:pk>/", views.CustomerDetail.as_view(), name="customer_detail"),
    path("<int:pk>/edit/", views.CustomerEdit.as_view(), name="customer_edit"),
]
