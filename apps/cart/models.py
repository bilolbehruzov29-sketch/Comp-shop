from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from apps.builder.models import PCBuild
from apps.catalog.models import Product
from apps.core.models import TimeStampedModel

MAX_QTY_PER_LINE = 20


class Cart(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name="cart"
    )
    session_key = models.CharField(max_length=40, blank=True, db_index=True)

    class Meta:
        verbose_name = _("cart")
        verbose_name_plural = _("carts")

    def __str__(self):
        return f"Cart #{self.pk}"

    def lines(self):
        return self.items.select_related("product__category", "product__brand").prefetch_related(
            "product__images", "build__items__product__category"
        )

    @property
    def total(self) -> Decimal:
        return sum((line.line_total for line in self.lines()), Decimal("0"))

    @property
    def count(self) -> int:
        return sum(line.quantity for line in self.items.all())


class CartItem(TimeStampedModel):
    """A cart line is either a single product or a complete PC build."""

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True, blank=True, related_name="+")
    build = models.ForeignKey(PCBuild, on_delete=models.CASCADE, null=True, blank=True, related_name="cart_items")
    quantity = models.PositiveSmallIntegerField(_("quantity"), default=1)

    class Meta:
        ordering = ["created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(Q(product__isnull=False, build__isnull=True) | Q(product__isnull=True, build__isnull=False)),
                name="cartitem_product_xor_build",
            ),
            models.UniqueConstraint(fields=["cart", "product"], condition=Q(product__isnull=False),
                                    name="unique_product_per_cart"),
        ]
        verbose_name = _("cart item")
        verbose_name_plural = _("cart items")

    @property
    def is_build(self):
        return self.build_id is not None

    @property
    def unit_price(self) -> Decimal:
        if self.is_build:
            return self.build.current_total
        return self.product.price

    @property
    def line_total(self) -> Decimal:
        return self.unit_price * self.quantity

    def stock_problems(self) -> list[str]:
        """Names of products that don't have enough stock for this line."""
        problems = []
        if self.is_build:
            for item in self.build.items.all():
                if item.product.stock < item.quantity * self.quantity or not item.product.is_active:
                    problems.append(item.product.name)
        elif self.product.stock < self.quantity or not self.product.is_active:
            problems.append(self.product.name)
        return problems

    @property
    def available(self):
        return not self.stock_problems()

    @property
    def max_quantity(self):
        if self.is_build:
            limits = [i.product.stock // max(i.quantity, 1) for i in self.build.items.all()]
            return max(1, min([MAX_QTY_PER_LINE] + limits))
        return max(1, min(MAX_QTY_PER_LINE, self.product.stock))
