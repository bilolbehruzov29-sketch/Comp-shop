from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.core.testing import make_product, make_user

from .models import Cart, CartItem


class CartTests(TestCase):
    def setUp(self):
        cache.clear()  # allauth login rate limits are cached per IP
        self.p = make_product("ssd", "690", stock=5)

    def add(self, product, qty=1, fetch=False):
        headers = {"HTTP_X_REQUESTED_WITH": "fetch"} if fetch else {}
        return self.client.post(reverse("cart:add", args=[product.pk]), {"quantity": qty}, **headers)

    def test_add_update_remove(self):
        r = self.add(self.p, 2, fetch=True)
        self.assertEqual(r.json()["count"], 2)
        item = CartItem.objects.get()
        self.client.post(reverse("cart:update", args=[item.pk]), {"quantity": 4})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 4)
        self.client.post(reverse("cart:remove", args=[item.pk]))
        self.assertFalse(CartItem.objects.exists())

    def test_quantity_limited_by_stock(self):
        self.add(self.p, 3)
        self.add(self.p, 10)
        self.assertEqual(CartItem.objects.get().quantity, 5)

    def test_out_of_stock_rejected(self):
        p = make_product("ssd", stock=0)
        r = self.add(p, fetch=True)
        self.assertEqual(r.status_code, 409)
        self.assertFalse(CartItem.objects.exists())

    def test_cart_page_and_total(self):
        self.add(self.p, 2)
        r = self.client.get(reverse("cart:detail"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["total"], self.p.price * 2)

    def test_cannot_touch_foreign_cart_item(self):
        other = Cart.objects.create(session_key="other")
        item = CartItem.objects.create(cart=other, product=self.p, quantity=1)
        self.add(self.p)  # creates own cart
        r = self.client.post(reverse("cart:remove", args=[item.pk]))
        self.assertEqual(r.status_code, 404)
        self.assertTrue(CartItem.objects.filter(pk=item.pk).exists())

    def test_anonymous_cart_merged_on_login(self):
        user = make_user(email="buyer@example.com")
        self.add(self.p, 2)
        self.client.post(reverse("account_login"), {"login": "buyer@example.com", "password": "Str0ng-pass!"})
        cart = Cart.objects.get(user=user)
        self.assertEqual(cart.items.get().quantity, 2)
        self.assertEqual(Cart.objects.filter(user__isnull=True).count(), 0)
