from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("core.urls")),
    path("raw-materials/", include("rawmaterials.urls")),
    path("products/", include("products.urls")),
    path("production/", include("production.urls")),
    path("inventory/", include("inventory.urls")),
    path("customers/", include("customers.urls")),
    path("sales/", include("sales.urls")),
    path("reports/", include("reports.urls")),
]
