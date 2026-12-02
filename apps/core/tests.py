from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import translation

from apps.core.testing import category
from apps.core.validators import format_phone, normalize_phone, validate_tj_phone


class I18nTests(TestCase):
    def test_tajik_is_default_language(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'lang="tg"')
        self.assertContains(r, "Компютере,")

    def test_russian_and_english_prefixes(self):
        self.assertContains(self.client.get("/ru/"), "Собрать компьютер")
        self.assertContains(self.client.get("/en/"), "Build a computer")

    def test_language_switch(self):
        r = self.client.post("/i18n/setlang/", {"language": "ru", "next": "/catalog/"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r["Location"], "/ru/catalog/")

    def test_translated_model_fields_with_fallback(self):
        cat = category("gpu")
        cat.name_tg, cat.name_ru, cat.name_en = "Видеокартаҳо", "Видеокарты", ""
        with translation.override("ru"):
            self.assertEqual(cat.name, "Видеокарты")
        with translation.override("en"):  # falls back to Tajik
            self.assertEqual(cat.name, "Видеокартаҳо")


class PhoneValidatorTests(TestCase):
    def test_normalize(self):
        self.assertEqual(normalize_phone("90 123 45 67"), "+992901234567")
        self.assertEqual(normalize_phone("+992 (90) 123-45-67"), "+992901234567")
        self.assertEqual(format_phone("+992901234567"), "+992 90 123 4567")

    def test_invalid(self):
        for bad in ("12345", "+7 999 123 45 67", "abc"):
            with self.assertRaises(ValidationError):
                validate_tj_phone(bad)


class PagesTests(TestCase):
    def test_public_pages(self):
        for url in ("/", "/catalog/", "/builder/", "/cart/", "/delivery/", "/contacts/", "/accounts/login/",
                    "/accounts/signup/", "/accounts/password/reset/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_404_page(self):
        self.assertEqual(self.client.get("/no-such-page/").status_code, 404)

    def test_security_headers(self):
        r = self.client.get("/")
        self.assertEqual(r["X-Frame-Options"], "DENY")
        self.assertEqual(r["X-Content-Type-Options"], "nosniff")
