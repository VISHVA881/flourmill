from django.urls import path

from . import views

urlpatterns = [
    path("", views.BatchList.as_view(), name="batch_list"),
    path("add/", views.batch_add, name="batch_add"),
]
