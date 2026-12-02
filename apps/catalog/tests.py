from django.test import TestCase
from django.urls import reverse

from apps.core.testing import make_product, make_user

from .models import Favorite


class CatalogTests(TestCase):
    def setUp(self):
        self.am5 = make_product("cpu", "2450", compat={"socket": "AM5", "cores": 6}, name="AMD Ryzen 5 7600")
        self.intel = make_product("cpu", "3650", compat={"socket": "LGA1700", "cores": 14}, name="Intel Core i5-14600K")
        self.hidden = make_product("cpu", "100", is_active=False, name="Hidden CPU")
        self.url = reverse("catalog:category", args=["cat-cpu"])

    def names(self, response):
        return [p.name for p in response.context["products"]]

    def test_category_lists_only_active(self):
        r = self.client.get(self.url)
        self.assertNotIn("Hidden CPU", self.names(r))
        self.assertEqual(len(self.names(r)), 2)

    def test_facet_filter(self):
        r = self.client.get(self.url, {"f_socket": "AM5"})
        self.assertEqual(self.names(r), ["AMD Ryzen 5 7600"])
        r = self.client.get(self.url, {"f_cores": "14"})
        self.assertEqual(self.names(r), ["Intel Core i5-14600K"])

    def test_price_filter_and_sort(self):
        r = self.client.get(self.url, {"sort": "price_desc"})
        self.assertEqual(self.names(r)[0], "Intel Core i5-14600K")
        r = self.client.get(self.url, {"price_max": "3000"})
        self.assertEqual(self.names(r), ["AMD Ryzen 5 7600"])

    def test_search(self):
        r = self.client.get(reverse("catalog:index"), {"q": "ryzen"})
        self.assertEqual(self.names(r), ["AMD Ryzen 5 7600"])

    def test_search_is_injection_safe(self):
        r = self.client.get(reverse("catalog:index"), {"q": "' OR 1=1; DROP TABLE catalog_product; --"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.names(r), [])

    def test_ajax_results_partial(self):
        r = self.client.get(self.url, HTTP_X_REQUESTED_WITH="fetch")
        self.assertTemplateUsed(r, "catalog/_results.html")
        self.assertTemplateNotUsed(r, "base.html")

    def test_product_page(self):
        r = self.client.get(self.am5.get_absolute_url())
        self.assertContains(r, "AMD Ryzen 5 7600")
        self.assertEqual(self.client.get(self.hidden.get_absolute_url()).status_code, 404)

    def test_favorite_toggle(self):
        url = reverse("catalog:toggle_favorite", args=[self.am5.pk])
        self.assertEqual(self.client.post(url, HTTP_X_REQUESTED_WITH="fetch").status_code, 401)
        user = make_user()
        self.client.force_login(user)
        self.assertTrue(self.client.post(url, HTTP_X_REQUESTED_WITH="fetch").json()["favorite"])
        self.assertTrue(Favorite.objects.filter(user=user, product=self.am5).exists())
        self.assertFalse(self.client.post(url, HTTP_X_REQUESTED_WITH="fetch").json()["favorite"])

    def test_csrf_enforced_on_favorites(self):
        from django.test import Client

        c = Client(enforce_csrf_checks=True)
        c.force_login(make_user())
        self.assertEqual(c.post(reverse("catalog:toggle_favorite", args=[self.am5.pk])).status_code, 403)

    def test_review_updates_rating(self):
        user = make_user()
        self.client.force_login(user)
        self.client.post(reverse("catalog:review", args=[self.am5.slug]), {"rating": 4, "text": "Хуб аст"})
        self.am5.refresh_from_db()
        self.assertEqual(float(self.am5.rating), 4.0)
        self.assertEqual(self.am5.reviews_count, 1)


class RenderImportTests(TestCase):
    def setUp(self):
        import tempfile

        from apps.core.testing import png_upload

        self.tmp = tempfile.mkdtemp()
        self.p = make_product("gpu", name="Render GPU")
        from PIL import Image

        for n in (1, 2):
            Image.new("RGBA", (40, 30), (10, 20, 30, 0)).save(f"{self.tmp}/{self.p.slug}-{n}.webp", "WEBP")
        Image.new("RGBA", (40, 30)).save(f"{self.tmp}/unknown-slug-1.webp", "WEBP")
        self.png_upload = png_upload

    def tearDown(self):
        import shutil

        from django.conf import settings

        shutil.rmtree(self.tmp, ignore_errors=True)
        shutil.rmtree(settings.MEDIA_ROOT, ignore_errors=True)

    def test_import_and_real_photo_priority(self):
        from apps.catalog.management.commands.import_product_renders import import_renders

        self.assertEqual(import_renders(self.tmp), 2)
        self.assertTrue(self.p.main_image.is_render)
        # re-import replaces instead of duplicating
        import_renders(self.tmp)
        self.assertEqual(self.p.images.count(), 2)
        # an uploaded photo always comes first
        self.p.images.create(image=self.png_upload("real.png"), alt="real")
        self.assertFalse(self.p.main_image.is_render)
        r = self.client.get(self.p.get_absolute_url())
        self.assertContains(r, "real")
