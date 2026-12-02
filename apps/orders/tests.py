import json
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.builder.models import PCBuild
from apps.catalog.models import Product
from apps.core import roles
from apps.core.testing import ids, make_city, make_product, make_user, pc_parts
from apps.notifications.models import Notification

from . import services
from .models import Order, OrderStatus, PaymentMethod, PaymentStatus

S = OrderStatus


class CheckoutMixin:
    def setUp(self):
        self.city = make_city()
        self.user = make_user(email="buyer@example.com", first_name="Ali", last_name="Karimov")
        self.client.force_login(self.user)
        self.p1 = make_product("ssd", "690", stock=5)
        self.p2 = make_product("ram", "1290", stock=3)

    def checkout(self, method=PaymentMethod.BANK_TRANSFER, **extra):
        data = {"first_name": "Ali", "last_name": "Karimov", "phone": "90 123 4567", "city": self.city.pk,
                "district": "Сино", "address": "пр. Рудаки, 45", "apartment": "12", "landmark": "ТЦ Садбарг",
                "comment": "", "payment_method": method, "save_address": "on"}
        data.update(extra)
        return self.client.post(reverse("orders:checkout"), data)

    def add(self, product, qty=1):
        self.client.post(reverse("cart:add", args=[product.pk]), {"quantity": qty})


class CheckoutTests(CheckoutMixin, TestCase):
    def test_checkout_requires_login(self):
        self.client.logout()
        r = self.client.get(reverse("orders:checkout"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/accounts/login/", r["Location"])

    def test_bank_transfer_order_snapshot_and_stock(self):
        self.add(self.p1, 2)
        self.add(self.p2, 1)
        r = self.checkout()
        order = Order.objects.get()
        self.assertRedirects(r, reverse("payments:pay", args=[order.number]))
        self.assertEqual(order.status, S.AWAITING_PAYMENT)
        self.assertEqual(order.payment_status, PaymentStatus.UNPAID)
        self.assertEqual(order.phone, "+992901234567")
        self.assertEqual(order.subtotal, Decimal("690") * 2 + Decimal("1290"))
        self.assertEqual(order.delivery_cost, Decimal("30"))
        self.assertEqual(order.total, order.subtotal + order.delivery_cost)
        self.assertEqual(order.payment.amount, order.total)
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.stock, 3)
        # price change in catalog must not affect the existing order
        Product.objects.filter(pk=self.p1.pk).update(price=Decimal("9999"))
        item = order.items.get(product=self.p1)
        self.assertEqual(item.unit_price, Decimal("690"))
        order.refresh_from_db()
        self.assertEqual(order.subtotal, Decimal("2670"))
        # cart emptied, address saved, history + notification created
        self.assertFalse(self.user.cart.items.exists())
        self.assertEqual(self.user.addresses.count(), 1)
        self.assertEqual(order.history.count(), 1)
        self.assertTrue(order.number.startswith("TS-"))

    def test_notification_on_order(self):
        self.add(self.p1)
        with self.captureOnCommitCallbacks(execute=True):
            self.checkout()
        self.assertTrue(Notification.objects.filter(user=self.user, kind="order_created").exists())

    def test_cash_on_delivery_initial_status(self):
        self.add(self.p1)
        r = self.checkout(PaymentMethod.CASH_ON_DELIVERY)
        order = Order.objects.get()
        self.assertRedirects(r, reverse("orders:detail", args=[order.number]))
        self.assertEqual(order.status, S.NEW)
        self.assertEqual(order.payment_status, PaymentStatus.UNPAID)

    def test_insufficient_stock_blocks_checkout(self):
        self.add(self.p2, 3)
        Product.objects.filter(pk=self.p2.pk).update(stock=1)
        self.checkout()
        self.assertFalse(Order.objects.exists())

    def test_invalid_phone_rejected(self):
        self.add(self.p1)
        r = self.checkout(phone="12345")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Order.objects.exists())

    def test_free_delivery_threshold_in_dushanbe(self):
        big = make_product("gpu", "7490", stock=2)
        self.add(big)
        self.checkout()
        self.assertEqual(Order.objects.get().delivery_cost, 0)

    def test_pc_build_order_freezes_component_prices(self):
        parts = pc_parts()
        self.client.post(reverse("builder:add_to_cart"), json.dumps({"slots": ids(parts), "name": "Gamer"}),
                         content_type="application/json")
        self.checkout()
        order = Order.objects.get()
        self.assertEqual(order.items.count(), 8)
        self.assertTrue(all(i.build_name == "Gamer" for i in order.items.all()))
        self.assertEqual(order.subtotal, sum(p.price for p in parts.values()))
        build = PCBuild.objects.get(name="Gamer")
        self.assertEqual(build.status, PCBuild.Status.ORDERED)
        Product.objects.filter(pk=parts["gpu"].pk).update(price=Decimal("1"))
        self.assertEqual(build.items.get(slot="gpu").price_snapshot, parts["gpu"].price)

    def test_customer_cancel_restores_stock(self):
        self.add(self.p1, 2)
        self.checkout()
        order = Order.objects.get()
        self.client.post(reverse("orders:cancel", args=[order.number]))
        order.refresh_from_db()
        self.p1.refresh_from_db()
        self.assertEqual(order.status, S.CANCELLED)
        self.assertEqual(self.p1.stock, 5)

    def test_other_user_cannot_view_order(self):
        self.add(self.p1)
        self.checkout()
        order = Order.objects.get()
        self.client.force_login(make_user())
        self.assertEqual(self.client.get(order.get_absolute_url()).status_code, 404)

    def test_order_pages(self):
        self.add(self.p1)
        self.checkout()
        order = Order.objects.get()
        self.assertEqual(self.client.get(order.get_absolute_url()).status_code, 200)
        self.assertContains(self.client.get(reverse("orders:mine")), order.number)


class StatusWorkflowTests(CheckoutMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.manager = make_user(role=roles.MANAGER)
        self.courier = make_user(role=roles.COURIER)

    def cash_order(self):
        self.add(self.p1)
        self.checkout(PaymentMethod.CASH_ON_DELIVERY)
        return Order.objects.get()

    def test_full_cash_flow(self):
        order = self.cash_order()
        for target in (S.CONFIRMED, S.ASSEMBLING, S.HANDED_TO_COURIER):
            services.change_status(order, target, self.manager)
        order.delivery.courier = self.courier
        order.delivery.save()
        services.change_status(order, S.IN_DELIVERY, self.courier)
        # cannot complete before cash is received
        services.change_status(order, S.DELIVERED, self.courier)
        order.refresh_from_db()
        with self.assertRaises(services.TransitionError):
            services.change_status(order, S.COMPLETED, self.manager)
        services.mark_cash_received(order, self.courier)
        order.refresh_from_db()
        self.assertEqual(order.payment_status, PaymentStatus.CONFIRMED)
        self.assertTrue(order.delivery.cash_collected)
        services.change_status(order, S.COMPLETED, self.manager)
        order.refresh_from_db()
        self.assertEqual(order.status, S.COMPLETED)
        self.assertEqual(list(order.history.values_list("status", flat=True)),
                         [S.NEW, S.CONFIRMED, S.ASSEMBLING, S.HANDED_TO_COURIER, S.IN_DELIVERY, S.DELIVERED,
                          S.DELIVERED, S.COMPLETED])

    def test_invalid_transition_rejected(self):
        order = self.cash_order()
        with self.assertRaises(services.TransitionError):
            services.change_status(order, S.DELIVERED, self.manager)

    def test_bank_order_cannot_be_confirmed_unpaid(self):
        self.add(self.p1)
        self.checkout()
        order = Order.objects.get()
        self.assertNotIn(S.CONFIRMED, services.allowed_transitions(order, self.manager))

    def test_courier_restricted_to_own_deliveries(self):
        order = self.cash_order()
        services.change_status(order, S.CONFIRMED, self.manager)
        services.change_status(order, S.HANDED_TO_COURIER, self.manager)
        other = make_user(role=roles.COURIER)
        order.delivery.courier = self.courier
        order.delivery.save()
        with self.assertRaises(services.TransitionError):
            services.change_status(order, S.IN_DELIVERY, other)
        with self.assertRaises(services.TransitionError):
            services.change_status(order, S.CANCELLED, self.courier)
        with self.assertRaises(services.TransitionError):
            services.mark_cash_received(order, other)

    def test_customer_cannot_change_status(self):
        order = self.cash_order()
        with self.assertRaises(services.TransitionError):
            services.change_status(order, S.CONFIRMED, self.user)

    def test_manager_cancel_restores_stock(self):
        order = self.cash_order()
        services.change_status(order, S.CANCELLED, self.manager, "no answer")
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.stock, 5)
