import random
from datetime import timedelta
from decimal import Decimal as D

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from customers.models import Customer
from inventory.services import move_stock
from production.models import ProductionBatch, ProductionOutput
from production.services import record_batch
from products.models import Product
from rawmaterials.models import Purchase, RawMaterial, Supplier
from sales.models import Order, OrderItem, Payment
from sales.services import generate_invoice


class Command(BaseCommand):
    help = "Load sample data (only into an empty database)."

    @transaction.atomic
    def handle(self, *args, **options):
        if RawMaterial.objects.exists() or Product.objects.exists():
            self.stdout.write("Data already exists. Nothing loaded.")
            return
        random.seed(7)
        today = timezone.localdate()

        wheat = RawMaterial.objects.create(name="Wheat", reorder_level_kg=2000)
        supplier = Supplier.objects.create(name="Demo Grain Traders", phone="0000000001")
        customers = [Customer.objects.create(name=f"Demo {n}", phone=f"000000001{i}")
                     for i, n in enumerate(["Kirana Store", "Bakery", "Hotel"])]
        atta5 = Product.objects.create(name="Chakki Atta", pack_size_kg=5, price=D("240"))
        atta10 = Product.objects.create(name="Chakki Atta", pack_size_kg=10, price=D("460"))
        maida = Product.objects.create(name="Maida", pack_size_kg=1, price=D("52"))
        products = [atta5, atta10, maida]

        for days_ago in range(150, -1, -5):
            date = today - timedelta(days=days_ago)
            qty = D(random.randrange(1000, 1400, 50))
            Purchase.objects.create(supplier=supplier, material=wheat, date=date,
                                    quantity_kg=qty, rate_per_kg=D("29.50"))
            move_stock(wheat, qty, f"Purchase from {supplier}")

            record_batch(
                ProductionBatch(date=date, material=wheat, input_kg=D("1000")),
                [ProductionOutput(product=atta5, packs=80),
                 ProductionOutput(product=atta10, packs=45),
                 ProductionOutput(product=maida, packs=100)])

            order = Order.objects.create(customer=random.choice(customers), date=date)
            for product in products:
                OrderItem.objects.create(order=order, product=product,
                                         packs=random.randint(25, 45))
            invoice = generate_invoice(order, date=date)
            if random.random() < 0.8:
                Payment.objects.create(invoice=invoice, date=date,
                                       amount=invoice.total, mode="upi")

        pending = Order.objects.create(customer=customers[0])
        OrderItem.objects.create(order=pending, product=atta5, packs=10)
        self.stdout.write(self.style.SUCCESS("Demo data loaded."))
