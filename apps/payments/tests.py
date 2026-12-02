import shutil

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.core import roles
from apps.core.testing import make_user, png_upload
from apps.orders.models import Order, OrderStatus, PaymentMethod, PaymentStatus
from apps.orders.services import TransitionError
from apps.orders.tests import CheckoutMixin

from . import services
from .models import BankAccount, PaymentReceipt


class BankTransferTests(CheckoutMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.manager = make_user(role=roles.MANAGER)
        BankAccount.objects.create(bank_name="Test Bank", recipient="TECHSTORE LLC", card_number="0000 1111 2222 3333")
        self.add(self.p1)
        self.checkout(PaymentMethod.BANK_TRANSFER)
        self.order = Order.objects.get()
        self.pay_url = reverse("payments:pay", args=[self.order.number])

    def tearDown(self):
        shutil.rmtree(settings.PRIVATE_MEDIA_ROOT, ignore_errors=True)

    def upload(self, f):
        return self.client.post(self.pay_url, {"file": f, "note": "card *1234"})

    def test_pay_page_shows_details(self):
        r = self.client.get(self.pay_url)
        self.assertContains(r, "TECHSTORE LLC")
        self.assertContains(r, "0000 1111 2222 3333")
        self.assertContains(r, self.order.number)

    def test_receipt_upload_sets_pending_review_not_paid(self):
        r = self.upload(png_upload())
        self.assertRedirects(r, self.pay_url)
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.PENDING_REVIEW)
        self.assertEqual(self.order.status, OrderStatus.PAYMENT_REVIEW)
        self.assertFalse(self.order.is_paid)
        receipt = PaymentReceipt.objects.get()
        self.assertTrue(receipt.file.name.startswith(f"receipts/{self.order.pk}/"))
        self.assertNotIn("receipt.png", receipt.file.name)  # random file name

    def test_fake_image_rejected(self):
        fake = SimpleUploadedFile("receipt.png", b"<?php echo 1; ?>", content_type="image/png")
        self.upload(fake)
        self.assertFalse(PaymentReceipt.objects.exists())

    def test_wrong_extension_rejected(self):
        self.upload(SimpleUploadedFile("receipt.exe", b"MZ\x90\x00", content_type="application/octet-stream"))
        self.assertFalse(PaymentReceipt.objects.exists())

    @override_settings(RECEIPT_MAX_UPLOAD_MB=0)
    def test_too_large_rejected(self):
        self.upload(png_upload())
        self.assertFalse(PaymentReceipt.objects.exists())

    def test_pdf_accepted(self):
        self.upload(SimpleUploadedFile("receipt.pdf", b"%PDF-1.4\n%test", content_type="application/pdf"))
        self.assertTrue(PaymentReceipt.objects.exists())

    def test_manager_confirms_payment(self):
        self.upload(png_upload())
        services.confirm_payment(self.order, self.manager, "OK, received")
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.CONFIRMED)
        self.assertEqual(self.order.status, OrderStatus.PAYMENT_CONFIRMED)
        self.assertEqual(PaymentReceipt.objects.get().status, PaymentReceipt.Status.ACCEPTED)
        self.assertEqual(self.order.payment.reviewed_by, self.manager)

    def test_manager_rejects_payment_requires_comment(self):
        self.upload(png_upload())
        with self.assertRaises(TransitionError):
            services.reject_payment(self.order, self.manager, "")
        services.reject_payment(self.order, self.manager, "Amount not received")
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.REJECTED)
        self.assertEqual(self.order.status, OrderStatus.AWAITING_PAYMENT)
        self.assertTrue(self.order.can_upload_receipt)  # customer may upload again

    def test_customer_cannot_confirm_own_payment(self):
        self.upload(png_upload())
        with self.assertRaises(TransitionError):
            services.confirm_payment(self.order, self.user)
        r = self.client.post(reverse("dashboard:order_payment", args=[self.order.number]), {"action": "confirm"})
        self.assertEqual(r.status_code, 403)
        self.order.refresh_from_db()
        self.assertNotEqual(self.order.payment_status, PaymentStatus.CONFIRMED)

    def test_receipt_file_access(self):
        self.upload(png_upload())
        url = reverse("payments:receipt", args=[PaymentReceipt.objects.get().pk])
        self.assertEqual(self.client.get(url).status_code, 200)          # owner
        self.client.force_login(make_user())
        self.assertEqual(self.client.get(url).status_code, 404)          # stranger
        self.client.force_login(self.manager)
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)                              # manager
        self.assertEqual(r["Cache-Control"], "private, no-store")

    def test_dashboard_confirm_flow(self):
        self.upload(png_upload())
        self.client.force_login(self.manager)
        r = self.client.post(reverse("dashboard:order_payment", args=[self.order.number]),
                             {"action": "confirm", "comment": "checked"})
        self.assertEqual(r.status_code, 302)
        self.order.refresh_from_db()
        self.assertEqual(self.order.payment_status, PaymentStatus.CONFIRMED)
