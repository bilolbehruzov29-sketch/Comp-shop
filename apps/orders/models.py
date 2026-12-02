from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.builder.models import PCBuild
from apps.catalog.models import Product
from apps.core.models import City, TimeStampedModel


class OrderStatus(models.TextChoices):
    NEW = "new", _("New order")
    AWAITING_PAYMENT = "awaiting_payment", _("Awaiting payment")
    PAYMENT_REVIEW = "payment_review", _("Payment under review")
    PAYMENT_CONFIRMED = "payment_confirmed", _("Payment confirmed")
    CONFIRMED = "confirmed", _("Order confirmed")
    ASSEMBLING = "assembling", _("Being assembled")
    HANDED_TO_COURIER = "handed_to_courier", _("Handed to courier")
    IN_DELIVERY = "in_delivery", _("Out for delivery")
    DELIVERED = "delivered", _("Delivered")
    COMPLETED = "completed", _("Completed")
    CANCELLED = "cancelled", _("Cancelled")


class PaymentMethod(models.TextChoices):
    BANK_TRANSFER = "bank_transfer", _("Bank transfer")
    CASH_ON_DELIVERY = "cash_on_delivery", _("Cash on delivery")


class PaymentStatus(models.TextChoices):
    UNPAID = "unpaid", _("Not paid")
    PENDING_REVIEW = "pending_review", _("Awaiting verification")
    CONFIRMED = "confirmed", _("Paid")
    REJECTED = "rejected", _("Rejected")
    REFUNDED = "refunded", _("Refunded")


class Order(TimeStampedModel):
    number = models.CharField(_("order number"), max_length=20, unique=True, blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders"
    )
    status = models.CharField(_("status"), max_length=20, choices=OrderStatus.choices, default=OrderStatus.NEW,
                              db_index=True)
    payment_method = models.CharField(_("payment method"), max_length=20, choices=PaymentMethod.choices)
    payment_status = models.CharField(_("payment status"), max_length=20, choices=PaymentStatus.choices,
                                      default=PaymentStatus.UNPAID, db_index=True)
    # Contact & delivery (copied, so later profile changes don't alter the order)
    first_name = models.CharField(_("first name"), max_length=80)
    last_name = models.CharField(_("last name"), max_length=80)
    phone = models.CharField(_("phone"), max_length=16)
    email = models.EmailField(_("email"), blank=True)
    city = models.ForeignKey(City, on_delete=models.PROTECT, verbose_name=_("city"))
    district = models.CharField(_("district / microdistrict"), max_length=100, blank=True)
    address = models.CharField(_("street, house"), max_length=200)
    apartment = models.CharField(_("apartment / office"), max_length=50, blank=True)
    landmark = models.CharField(_("landmark"), max_length=200, blank=True)
    comment = models.TextField(_("comment"), blank=True, max_length=1000)
    # Money (TJS) — fixed at checkout
    subtotal = models.DecimalField(_("goods"), max_digits=12, decimal_places=2)
    delivery_cost = models.DecimalField(_("delivery"), max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(_("total"), max_digits=12, decimal_places=2)
    language = models.CharField(max_length=5, default="tg")
    stock_restored = models.BooleanField(default=False, editable=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("order")
        verbose_name_plural = _("orders")

    def __str__(self):
        return self.number or f"Order #{self.pk}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.number:
            self.number = f"TS-{timezone.localdate():%y%m}-{self.pk:05d}"
            super().save(update_fields=["number"])

    def get_absolute_url(self):
        return reverse("orders:detail", args=[self.number])

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def full_address(self):
        parts = [str(self.city), self.district, self.address, self.apartment]
        return ", ".join(p for p in parts if p)

    @property
    def is_bank_transfer(self):
        return self.payment_method == PaymentMethod.BANK_TRANSFER

    @property
    def is_paid(self):
        return self.payment_status == PaymentStatus.CONFIRMED

    @property
    def can_upload_receipt(self):
        return (
            self.is_bank_transfer
            and self.payment_status in (PaymentStatus.UNPAID, PaymentStatus.REJECTED)
            and self.status not in (OrderStatus.CANCELLED, OrderStatus.COMPLETED)
        )

    @property
    def can_cancel(self):
        return self.status in (OrderStatus.NEW, OrderStatus.AWAITING_PAYMENT, OrderStatus.PAYMENT_REVIEW) and \
            self.payment_status != PaymentStatus.CONFIRMED

    def grouped_items(self):
        """Return (single_items, {build_name: [items]}) for display."""
        singles, builds = [], {}
        for item in self.items.all():
            if item.build_name:
                builds.setdefault((item.build_id, item.build_name), []).append(item)
            else:
                singles.append(item)
        return singles, builds


class OrderItem(models.Model):
    """Snapshot of a purchased product: name and price are copied so that
    later catalog changes never alter existing orders."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, related_name="order_items")
    product_name = models.CharField(_("product"), max_length=200)
    sku = models.CharField(_("SKU"), max_length=40)
    unit_price = models.DecimalField(_("price"), max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField(_("quantity"))
    build = models.ForeignKey(PCBuild, on_delete=models.SET_NULL, null=True, blank=True, related_name="order_items")
    build_name = models.CharField(_("PC build"), max_length=100, blank=True)
    slot = models.CharField(max_length=20, blank=True)

    class Meta:
        ordering = ["id"]
        verbose_name = _("order item")
        verbose_name_plural = _("order items")

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"

    @property
    def line_total(self):
        return self.unit_price * self.quantity


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="history")
    status = models.CharField(_("status"), max_length=20, choices=OrderStatus.choices)
    payment_status = models.CharField(_("payment status"), max_length=20, choices=PaymentStatus.choices, blank=True)
    comment = models.CharField(_("comment"), max_length=500, blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        verbose_name = _("status change")
        verbose_name_plural = _("status history")


class Delivery(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", _("Not assigned")
        ASSIGNED = "assigned", _("Courier assigned")
        IN_TRANSIT = "in_transit", _("On the way")
        DELIVERED = "delivered", _("Delivered")
        FAILED = "failed", _("Delivery failed")

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="delivery")
    courier = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="deliveries",
        verbose_name=_("courier"),
    )
    status = models.CharField(_("delivery status"), max_length=20, choices=Status.choices, default=Status.PENDING)
    scheduled_date = models.DateField(_("planned date"), null=True, blank=True)
    delivered_at = models.DateTimeField(_("delivered at"), null=True, blank=True)
    cash_collected = models.BooleanField(_("cash received"), default=False)
    notes = models.CharField(_("courier notes"), max_length=500, blank=True)

    class Meta:
        verbose_name = _("delivery")
        verbose_name_plural = _("deliveries")

    def __str__(self):
        return f"Delivery {self.order}"
