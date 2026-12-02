from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Product
from apps.core.models import TimeStampedModel


class Slot(models.TextChoices):
    CPU = "cpu", _("Processor")
    GPU = "gpu", _("Graphics card")
    MOTHERBOARD = "motherboard", _("Motherboard")
    RAM = "ram", _("Memory")
    SSD = "ssd", _("SSD")
    PSU = "psu", _("Power supply")
    CASE = "case", _("Case")
    COOLER = "cooler", _("Cooling")


SLOT_ORDER = ["cpu", "gpu", "motherboard", "ram", "ssd", "psu", "case", "cooler"]


class PCBuild(TimeStampedModel):
    class Status(models.TextChoices):
        SAVED = "saved", _("Saved")
        IN_CART = "in_cart", _("In cart")
        ORDERED = "ordered", _("Ordered")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name="pc_builds"
    )
    session_key = models.CharField(max_length=40, blank=True, db_index=True)
    name = models.CharField(_("name"), max_length=100)
    status = models.CharField(_("status"), max_length=10, choices=Status.choices, default=Status.SAVED)
    total_power = models.PositiveIntegerField(_("estimated power, W"), default=0)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = _("PC build")
        verbose_name_plural = _("PC builds")

    def __str__(self):
        return self.name

    @property
    def current_total(self) -> Decimal:
        return sum((i.product.price * i.quantity for i in self.items.all()), Decimal("0"))

    @property
    def snapshot_total(self) -> Decimal:
        return sum((i.price_snapshot * i.quantity for i in self.items.all()), Decimal("0"))

    @property
    def thumbnail(self):
        """Main image of the chosen case (or GPU) for compact previews."""
        items = {i.slot: i for i in self.items.all()}
        for slot in ("case", "gpu", "motherboard"):
            if slot in items:
                img = items[slot].product.main_image
                if img:
                    return img
        return None

    def selection(self) -> dict:
        """Return {"slots": {slot: product_id}, "ram_qty": n} for the configurator."""
        data = {"slots": {}, "ram_qty": 1}
        for item in self.items.all():
            data["slots"][item.slot] = item.product_id
            if item.slot == Slot.RAM:
                data["ram_qty"] = item.quantity
        return data


class PCBuildItem(models.Model):
    build = models.ForeignKey(PCBuild, on_delete=models.CASCADE, related_name="items")
    slot = models.CharField(_("slot"), max_length=20, choices=Slot.choices)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="build_items")
    quantity = models.PositiveSmallIntegerField(_("quantity"), default=1)
    price_snapshot = models.DecimalField(_("price at the moment of saving"), max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["build", "id"]
        constraints = [models.UniqueConstraint(fields=["build", "slot"], name="unique_slot_per_build")]
        verbose_name = _("build component")
        verbose_name_plural = _("build components")

    def __str__(self):
        return f"{self.get_slot_display()}: {self.product}"

    @property
    def line_total(self):
        return self.price_snapshot * self.quantity
