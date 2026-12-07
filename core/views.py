from datetime import timedelta
from decimal import Decimal

from django.db.models import F, Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.utils import timezone

from production.models import ProductionBatch
from products.models import Product
from rawmaterials.models import RawMaterial
from sales.models import Invoice, Order, OrderItem, Payment


def total(queryset, field):
    return queryset.aggregate(t=Sum(field))["t"] or Decimal("0")


def material_forecast(today):
    """Days of raw material left, based on average use over the last 30 days."""
    since = today - timedelta(days=29)
    rows = []
    for material in RawMaterial.objects.all():
        used = total(ProductionBatch.objects.filter(
            material=material, date__range=(since, today)), "input_kg")
        daily = used / 30
        rows.append({
            "material": material,
            "daily": daily,
            "days_left": int(material.stock_kg / daily) if daily else None,
        })
    return rows


def dashboard(request):
    today = timezone.localdate()
    month_start = today.replace(day=1)

    monthly = list(Invoice.objects.annotate(month=TruncMonth("date"))
                   .values("month").annotate(amount=Sum("total")).order_by("-month")[:6])[::-1]
    peak = max((m["amount"] for m in monthly), default=0)
    for m in monthly:
        m["width"] = int(m["amount"] * 100 / peak) if peak else 0

    batches = ProductionBatch.objects.filter(date__gte=month_start).prefetch_related(
        "outputs__product")
    used = sum((b.input_kg for b in batches), Decimal("0"))
    produced = sum((b.output_kg for b in batches), Decimal("0"))

    return render(request, "dashboard.html", {
        "sales_today": total(Invoice.objects.filter(date=today), "total"),
        "sales_month": total(Invoice.objects.filter(date__gte=month_start), "total"),
        "outstanding": total(Invoice.objects, "total") - total(Payment.objects, "amount"),
        "pending_orders": Order.objects.filter(status=Order.PENDING).count(),
        "produced_month": produced,
        "yield_month": (produced * 100 / used) if used else None,
        "monthly": monthly,
        "top_products": [
            {"product": Product.objects.get(pk=r["product"]), "packs": r["sold"]}
            for r in OrderItem.objects.filter(order__status=Order.BILLED)
            .values("product").annotate(sold=Sum("packs")).order_by("-sold")[:5]
        ],
        "forecast": material_forecast(today),
        "low_products": Product.objects.filter(stock_packs__lte=F("reorder_level")),
    })
