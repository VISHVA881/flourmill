from decimal import Decimal as D
from io import StringIO

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from customers.models import Customer
from inventory.models import StockMovement
from inventory.services import move_stock
from production.models import ProductionBatch
from products.models import Product
from rawmaterials.models import RawMaterial, Supplier
from sales.models import Invoice, Order, OrderItem
from sales.services import generate_invoice


class FlowTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_user("tester"))
        self.wheat = RawMaterial.objects.create(name="Wheat")
        self.supplier = Supplier.objects.create(name="S", phone="1")
        self.atta = Product.objects.create(name="Atta", pack_size_kg=5, price=D("200"))
        self.customer = Customer.objects.create(name="C", phone="2")
        self.today = timezone.localdate().isoformat()

    def lines(self, prefix, **line):
        data = {f"{prefix}-TOTAL_FORMS": 1, f"{prefix}-INITIAL_FORMS": 0,
                f"{prefix}-MIN_NUM_FORMS": 1, f"{prefix}-MAX_NUM_FORMS": 1000}
        data.update({f"{prefix}-0-{k}": v for k, v in line.items()})
        return data

    def batch(self, input_kg, packs):
        return self.client.post(reverse("batch_add"), {
            "date": self.today, "material": self.wheat.pk, "input_kg": input_kg,
            **self.lines("outputs", product=self.atta.pk, packs=packs)})

    def test_purchase_to_payment(self):
        self.client.post(reverse("purchase_add"), {
            "date": self.today, "supplier": self.supplier.pk, "material": self.wheat.pk,
            "quantity_kg": 100, "rate_per_kg": 30})
        self.assertEqual(self.batch(50, 8).status_code, 302)
        self.wheat.refresh_from_db()
        self.atta.refresh_from_db()
        self.assertEqual((self.wheat.stock_kg, self.atta.stock_packs), (D("50"), 8))

        self.client.post(reverse("order_add"), {
            "date": self.today, "customer": self.customer.pk, "discount_percent": 10,
            **self.lines("items", product=self.atta.pk, packs=5)})
        order = Order.objects.get()
        self.client.post(reverse("order_bill", args=[order.pk]))
        invoice = Invoice.objects.get()
        # 5 x 200 = 1000, less 10% = 900, plus 5% GST = 945
        self.assertEqual(invoice.total, D("945.00"))
        url = reverse("invoice_detail", args=[invoice.pk])
        self.assertContains(self.client.post(url, {
            "date": self.today, "amount": 1000, "mode": "cash"}), "is due")
        self.client.post(url, {"date": self.today, "amount": 945, "mode": "cash"})
        self.assertEqual(invoice.balance, 0)

    def test_batch_rejected_without_stock_or_with_impossible_output(self):
        self.assertContains(self.batch(50, 8), "Not enough stock")
        move_stock(self.wheat, D("100"), "test")
        self.assertContains(self.batch(10, 8), "cannot be more than")
        self.assertEqual(ProductionBatch.objects.count(), 0)

    def test_billing_without_stock_changes_nothing(self):
        order = Order.objects.create(customer=self.customer)
        OrderItem.objects.create(order=order, product=self.atta, packs=1)
        with self.assertRaises(ValidationError):
            generate_invoice(order)
        order.refresh_from_db()
        self.assertEqual((order.status, Invoice.objects.count(),
                          StockMovement.objects.count()), ("pending", 0, 0))

    def test_login_required(self):
        self.client.logout()
        self.assertRedirects(self.client.get("/"), "/login/?next=/")


class PageSmokeTests(TestCase):
    def test_every_page_opens_with_demo_data(self):
        call_command("seed_demo", stdout=StringIO())
        self.client.force_login(User.objects.create_user("tester"))
        names = ["dashboard", "material_list", "material_add", "supplier_list",
                 "supplier_add", "purchase_list", "purchase_add", "batch_list",
                 "batch_add", "product_list", "product_add", "inventory",
                 "stock_adjust", "customer_list", "customer_add", "order_list",
                 "order_add", "invoice_list", "reports"]
        for name in names:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        for name, model in [("material_edit", RawMaterial), ("supplier_edit", Supplier),
                            ("product_edit", Product), ("customer_edit", Customer),
                            ("customer_detail", Customer), ("order_detail", Order),
                            ("invoice_detail", Invoice)]:
            url = reverse(name, args=[model.objects.first().pk])
            self.assertEqual(self.client.get(url).status_code, 200, name)
        for kind in ["sales", "purchases", "production", "dues"]:
            self.assertEqual(self.client.get(f"/reports/?report={kind}").status_code, 200)
            self.assertEqual(self.client.get(
                f"/reports/?report={kind}&export=csv").status_code, 200)
