from datetime import timedelta

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.core.testing import make_city, make_user
from apps.notifications import sms

from . import phone as phone_service
from .models import PhoneVerification, User


class SignupTests(TestCase):
    def setUp(self):
        cache.clear()  # allauth rate limits live in the cache

    def test_signup_creates_profile_and_welcome_notification(self):
        r = self.client.post(reverse("account_signup"), {
            "first_name": "Нигина", "last_name": "Раҳимова", "email": "Nigina@Example.com",
            "phone": "+992 93 555 1122", "password1": "Very-strong-9", "password2": "Very-strong-9"})
        self.assertEqual(r.status_code, 302, r.content.decode()[:300] if r.status_code != 302 else "")
        user = User.objects.get(email="nigina@example.com")
        self.assertEqual(user.first_name, "Нигина")
        self.assertEqual(user.phone, "+992935551122")
        self.assertFalse(user.phone_verified)
        self.assertTrue(hasattr(user, "profile"))
        self.assertTrue(user.notifications.filter(kind="registration").exists())
        self.assertTrue(user.check_password("Very-strong-9"))
        self.assertNotEqual(user.password, "Very-strong-9")

    def test_weak_password_rejected(self):
        self.client.post(reverse("account_signup"), {"first_name": "A", "last_name": "B", "email": "a@b.tj",
                                                     "password1": "12345678", "password2": "12345678"})
        self.assertFalse(User.objects.filter(email="a@b.tj").exists())

    def test_login_rate_limited(self):
        make_user(email="victim@example.com")
        for _ in range(6):
            r = self.client.post(reverse("account_login"), {"login": "victim@example.com", "password": "wrong"})
        self.assertIn(r.status_code, (200, 429))
        r = self.client.post(reverse("account_login"), {"login": "victim@example.com", "password": "Str0ng-pass!"})
        self.assertNotEqual(r.status_code, 302)  # blocked even with the right password


@override_settings(SMS_BACKEND="locmem", PHONE_CODE_RESEND_SECONDS=60, PHONE_CODE_MAX_ATTEMPTS=3,
                   PHONE_CODE_MAX_PER_HOUR=3)
class PhoneVerificationTests(TestCase):
    def setUp(self):
        sms.outbox.clear()
        self.user = make_user()

    def sent_code(self):
        return sms.outbox[-1]["text"].split(": ")[1][:6]

    def test_code_sent_hashed_and_verified(self):
        phone_service.send_code(self.user, "+992901234567")
        code = self.sent_code()
        v = PhoneVerification.objects.get()
        self.assertEqual(len(code), 6)
        self.assertNotIn(code, v.code_hash)
        self.assertTrue(phone_service.verify_code(self.user, code))
        self.user.refresh_from_db()
        self.assertTrue(self.user.phone_verified)
        self.assertEqual(self.user.phone, "+992901234567")

    def test_wrong_attempts_are_limited(self):
        phone_service.send_code(self.user, "+992901234567")
        code = self.sent_code()
        wrong = "000000" if code != "000000" else "111111"
        for _ in range(3):
            with self.assertRaises(phone_service.VerificationError):
                phone_service.verify_code(self.user, wrong)
        with self.assertRaises(phone_service.VerificationError):
            phone_service.verify_code(self.user, code)  # blocked after max attempts
        self.user.refresh_from_db()
        self.assertFalse(self.user.phone_verified)

    def test_code_expires(self):
        phone_service.send_code(self.user, "+992901234567")
        code = self.sent_code()
        PhoneVerification.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        with self.assertRaises(phone_service.VerificationError):
            phone_service.verify_code(self.user, code)

    def test_resend_cooldown_and_hourly_limit(self):
        phone_service.send_code(self.user, "+992901234567")
        with self.assertRaises(phone_service.VerificationError):
            phone_service.send_code(self.user, "+992901234567")
        for _ in range(2):
            PhoneVerification.objects.update(created_at=timezone.now() - timedelta(minutes=5))
            phone_service.send_code(self.user, "+992901234567")
        PhoneVerification.objects.update(created_at=timezone.now() - timedelta(minutes=5))
        with self.assertRaises(phone_service.VerificationError):  # 4th code within an hour
            phone_service.send_code(self.user, "+992901234567")

    def test_new_code_invalidates_previous(self):
        phone_service.send_code(self.user, "+992901234567")
        first = self.sent_code()
        PhoneVerification.objects.update(created_at=timezone.now() - timedelta(minutes=5))
        phone_service.send_code(self.user, "+992901234567")
        if first != self.sent_code():
            with self.assertRaises(phone_service.VerificationError):
                phone_service.verify_code(self.user, first)

    @override_settings(SMS_BACKEND="none")
    def test_disabled_provider_is_reported_honestly(self):
        with self.assertRaises(phone_service.VerificationError):
            phone_service.send_code(self.user, "+992901234567")
        self.assertFalse(PhoneVerification.objects.exists())
        self.client.force_login(self.user)
        r = self.client.get(reverse("accounts:phone"))
        self.assertFalse(r.context["sms_available"])

    @override_settings(SMS_BACKEND="console", DEBUG=False)
    def test_console_backend_refused_in_production(self):
        with self.assertRaises(phone_service.VerificationError):
            phone_service.send_code(self.user, "+992901234567")

    def test_phone_page_flow(self):
        self.client.force_login(self.user)
        self.client.post(reverse("accounts:phone"), {"action": "send", "phone": "93 555 1122"})
        self.client.post(reverse("accounts:phone"), {"action": "verify", "code": self.sent_code()})
        self.user.refresh_from_db()
        self.assertTrue(self.user.phone_verified)


class CabinetTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)
        self.city = make_city()

    def test_cabinet_pages(self):
        for name in ("accounts:profile", "accounts:addresses", "accounts:address_add", "accounts:settings",
                     "accounts:phone", "orders:mine", "orders:history", "builder:mine", "catalog:favorites",
                     "notifications:list"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_address_crud_and_single_default(self):
        data = {"label": "Дом", "recipient": "Ali", "phone": "901234567", "city": self.city.pk,
                "street": "Rudaki 1", "is_default": "on"}
        self.client.post(reverse("accounts:address_add"), data)
        self.client.post(reverse("accounts:address_add"), dict(data, street="Somoni 5"))
        self.assertEqual(self.user.addresses.count(), 2)
        self.assertEqual(self.user.addresses.filter(is_default=True).count(), 1)
        other = make_user()
        foreign = other.addresses.create(recipient="x", phone="+992900000000", city=self.city, street="y")
        self.assertEqual(self.client.post(reverse("accounts:address_delete", args=[foreign.pk])).status_code, 404)

    def test_settings_change_language(self):
        self.client.post(reverse("accounts:settings"), {"language": "ru", "theme": "light", "notify_email": "on"})
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.language, "ru")
        self.assertEqual(self.user.profile.theme, "light")


class ColourSchemeTests(TestCase):
    def test_cookie_applies_scheme_for_guests(self):
        self.client.cookies["accent"] = "pink"
        self.assertContains(self.client.get("/"), 'data-accent="pink"')

    def test_invalid_cookie_falls_back(self):
        self.client.cookies["accent"] = "<script>"
        self.assertContains(self.client.get("/"), 'data-accent="sand"')

    def test_settings_save_scheme(self):
        user = make_user()
        self.client.force_login(user)
        r = self.client.post(reverse("accounts:settings"), {"language": "tg", "theme": "dark", "accent": "blue"})
        self.assertEqual(r.cookies["accent"].value, "blue")
        user.profile.refresh_from_db()
        self.assertEqual(user.profile.accent, "blue")
        del self.client.cookies["accent"]
        self.assertContains(self.client.get("/"), 'data-accent="blue"')  # taken from the profile
