import uuid

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.i18n import TranslatedField
from apps.core.models import TimeStampedModel
from apps.core.validators import validate_receipt_file
from apps.orders.models import Order, PaymentMethod, PaymentStatus


def private_storage():
    """Storage outside MEDIA_URL: receipts are only served through a
    permission-checked view."""
    return FileSystemStorage(location=settings.PRIVATE_MEDIA_ROOT, base_url=None)


def receipt_upload_to(instance, filename):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "bin"
    return f"receipts/{instance.payment.order_id}/{uuid.uuid4().hex}.{ext}"


class BankAccount(TimeStampedModel):
    """Store's payment details shown to customers (managed by administrators).

    Customers' card data is never collected or stored."""

    bank_name = models.CharField(_("bank"), max_length=120)
    recipient = models.CharField(_("recipient"), max_length=150)
    card_number = models.CharField(_("card number"), max_length=30, blank=True)
    account_number = models.CharField(_("account number"), max_length=40, blank=True)
    phone = models.CharField(_("phone for transfer"), max_length=20, blank=True)
    instructions_tg = models.TextField(_("instructions (Tajik)"), blank=True)
    instructions_ru = models.TextField(_("instructions (Russian)"), blank=True)
    instructions_en = models.TextField(_("instructions (English)"), blank=True)
    is_active = models.BooleanField(_("active"), default=True)
    sort_order = models.PositiveIntegerField(_("order"), default=0)

    instructions = TranslatedField("instructions")

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = _("bank details")
        verbose_name_plural = _("bank details")

    def __str__(self):
        return f"{self.bank_name} — {self.recipient}"


class Payment(TimeStampedModel):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    method = models.CharField(_("method"), max_length=20, choices=PaymentMethod.choices)
    amount = models.DecimalField(_("amount, TJS"), max_digits=12, decimal_places=2)
    status = models.CharField(_("status"), max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.UNPAID)
    bank_account = models.ForeignKey(BankAccount, on_delete=models.SET_NULL, null=True, blank=True,
                                     verbose_name=_("paid to"))
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name="+")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    admin_comment = models.CharField(_("administrator comment"), max_length=500, blank=True)

    class Meta:
        verbose_name = _("payment")
        verbose_name_plural = _("payments")

    def __str__(self):
        return f"Payment {self.order}"


class PaymentReceipt(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", _("Awaiting verification")
        ACCEPTED = "accepted", _("Accepted")
        REJECTED = "rejected", _("Rejected")

    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name="receipts")
    file = models.FileField(_("receipt"), upload_to=receipt_upload_to, storage=private_storage,
                            validators=[validate_receipt_file])
    original_name = models.CharField(max_length=200, blank=True)
    content_type = models.CharField(max_length=60, blank=True)
    note = models.CharField(_("note for the manager"), max_length=300, blank=True)
    status = models.CharField(_("status"), max_length=10, choices=Status.choices, default=Status.PENDING)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                    related_name="+")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name="+")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_comment = models.CharField(_("comment"), max_length=500, blank=True)

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = _("payment receipt")
        verbose_name_plural = _("payment receipts")

    def __str__(self):
        return f"Receipt for {self.payment.order}"

    @property
    def is_pdf(self):
        return self.file.name.lower().endswith(".pdf")
