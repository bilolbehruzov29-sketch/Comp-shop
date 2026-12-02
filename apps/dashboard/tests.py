from django.test import TestCase
from django.urls import reverse

from apps.core import roles
from apps.core.testing import make_product, make_user


class DashboardAccessTests(TestCase):
    def setUp(self):
        self.customer = make_user()
        self.manager = make_user(role=roles.MANAGER)
        self.courier = make_user(role=roles.COURIER)
        self.admin = make_user(role=roles.ADMIN)

    def get(self, user, name, *args):
        self.client.force_login(user)
        return self.client.get(reverse(name, args=args))

    def test_customer_forbidden(self):
        for name in ("dashboard:index", "dashboard:orders", "dashboard:products", "dashboard:users"):
            self.assertEqual(self.get(self.customer, name).status_code, 403, name)

    def test_anonymous_redirected_to_login(self):
        r = self.client.get(reverse("dashboard:index"))
        self.assertEqual(r.status_code, 302)

    def test_manager_access(self):
        for name in ("dashboard:index", "dashboard:orders", "dashboard:payments", "dashboard:products",
                     "dashboard:categories", "dashboard:deliveries", "dashboard:product_add"):
            self.assertEqual(self.get(self.manager, name).status_code, 200, name)
        self.assertEqual(self.get(self.manager, "dashboard:users").status_code, 403)
        self.assertEqual(self.get(self.manager, "dashboard:bank_accounts").status_code, 403)

    def test_courier_access(self):
        self.assertEqual(self.get(self.courier, "dashboard:deliveries").status_code, 200)
        self.assertEqual(self.get(self.courier, "dashboard:index").status_code, 302)  # -> deliveries
        self.assertEqual(self.get(self.courier, "dashboard:orders").status_code, 403)
        self.assertEqual(self.get(self.courier, "dashboard:products").status_code, 403)

    def test_admin_access(self):
        for name in ("dashboard:users", "dashboard:bank_accounts", "dashboard:cities", "dashboard:index"):
            self.assertEqual(self.get(self.admin, name).status_code, 200, name)

    def test_quick_price_stock_update(self):
        p = make_product("gpu", "7490", stock=5)
        self.client.force_login(self.manager)
        self.client.post(reverse("dashboard:product_quick", args=[p.pk]),
                         {"price": "6990", "old_price": "7490", "stock": "12", "is_active": "on"})
        p.refresh_from_db()
        self.assertEqual((int(p.price), int(p.old_price), p.stock), (6990, 7490, 12))
        self.assertTrue(p.is_special)

    def test_admin_assigns_role(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("dashboard:user_update", args=[self.customer.pk]),
                         {"action": "role", "role": roles.COURIER})
        self.customer = type(self.customer).objects.get(pk=self.customer.pk)
        self.assertTrue(roles.has_role(self.customer, roles.COURIER))
        self.assertFalse(roles.has_role(self.customer, roles.MANAGER))

    def test_manager_cannot_assign_roles(self):
        self.client.force_login(self.manager)
        r = self.client.post(reverse("dashboard:user_update", args=[self.customer.pk]),
                             {"action": "role", "role": roles.ADMIN})
        self.assertEqual(r.status_code, 403)
