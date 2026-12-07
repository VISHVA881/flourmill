from django.urls import path

from . import views

urlpatterns = [
    path("", views.overview, name="inventory"),
    path("adjust/", views.adjust, name="stock_adjust"),
]
