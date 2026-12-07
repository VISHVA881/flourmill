from django.contrib import admin

from .models import Supplier, RawMaterial

admin.site.register([Supplier, RawMaterial])
