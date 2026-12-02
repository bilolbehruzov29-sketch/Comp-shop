from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, Count
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from apps.core.i18n import TranslatedField
from apps.core.models import TimeStampedModel
from apps.core.validators import validate_model_3d, validate_product_image


class ComponentKind(models.TextChoices):
    """Machine-readable type of a category; drives filters, illustrations
    and the PC configurator slots."""

    CPU = "cpu", _("Processor")
    GPU = "gpu", _("Graphics card")
    MOTHERBOARD = "motherboard", _("Motherboard")
    RAM = "ram", _("Memory")
    SSD = "ssd", _("SSD")
    HDD = "hdd", _("HDD")
    PSU = "psu", _("Power supply")
    CASE = "case", _("Case")
    COOLER = "cooler", _("Cooling")
    MONITOR = "monitor", _("Monitor")
    KEYBOARD = "keyboard", _("Keyboard")
    MOUSE = "mouse", _("Mouse")
    GAMING_PC = "gaming_pc", _("Gaming PC")
    OFFICE_PC = "office_pc", _("Office PC")
    LAPTOP = "laptop", _("Laptop")
    GAMING_LAPTOP = "gaming_laptop", _("Gaming laptop")
    WORKSTATION = "workstation", _("Workstation")


class CategoryGroup(models.TextChoices):
    COMPONENTS = "components", _("Components & peripherals")
    READY = "ready", _("Ready-made systems")


class Category(TimeStampedModel):
    slug = models.SlugField(_("slug"), unique=True, max_length=80)
    kind = models.CharField(_("type"), max_length=20, choices=ComponentKind.choices)
    group = models.CharField(_("group"), max_length=20, choices=CategoryGroup.choices)
    name_tg = models.CharField(_("name (Tajik)"), max_length=120)
    name_ru = models.CharField(_("name (Russian)"), max_length=120)
    name_en = models.CharField(_("name (English)"), max_length=120)
    description_tg = models.TextField(_("description (Tajik)"), blank=True)
    description_ru = models.TextField(_("description (Russian)"), blank=True)
    description_en = models.TextField(_("description (English)"), blank=True)
    icon = models.CharField(_("icon"), max_length=40, default="cpu", help_text=_("Bootstrap Icons name"))
    sort_order = models.PositiveIntegerField(_("order"), default=0)
    is_active = models.BooleanField(_("active"), default=True)

    name = TranslatedField("name")
    description = TranslatedField("description")

    class Meta:
        ordering = ["group", "sort_order", "slug"]
        verbose_name = _("category")
        verbose_name_plural = _("categories")

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:category", args=[self.slug])

    @property
    def illustration(self):
        return f"img/products/{self.kind}.svg"


class Brand(models.Model):
    name = models.CharField(_("name"), max_length=80, unique=True)
    slug = models.SlugField(_("slug"), unique=True, max_length=80)
    country = models.CharField(_("country"), max_length=60, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = _("manufacturer")
        verbose_name_plural = _("manufacturers")

    def __str__(self):
        return self.name


class ProductQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True, category__is_active=True)

    def in_stock(self):
        return self.filter(stock__gt=0)

    def with_relations(self):
        return self.select_related("category", "brand").prefetch_related("images")


class Product(TimeStampedModel):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products", verbose_name=_("category"))
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="products", verbose_name=_("manufacturer"))
    name = models.CharField(_("name"), max_length=200)
    slug = models.SlugField(_("slug"), unique=True, max_length=220)
    sku = models.CharField(_("SKU"), max_length=40, unique=True)
    short_description_tg = models.CharField(_("short description (Tajik)"), max_length=300, blank=True)
    short_description_ru = models.CharField(_("short description (Russian)"), max_length=300, blank=True)
    short_description_en = models.CharField(_("short description (English)"), max_length=300, blank=True)
    description_tg = models.TextField(_("description (Tajik)"), blank=True)
    description_ru = models.TextField(_("description (Russian)"), blank=True)
    description_en = models.TextField(_("description (English)"), blank=True)
    price = models.DecimalField(
        _("price, TJS"), max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0"))]
    )
    old_price = models.DecimalField(
        _("old price, TJS"), max_digits=12, decimal_places=2, null=True, blank=True,
        help_text=_("Filled in → the product is shown as a special offer"),
    )
    stock = models.PositiveIntegerField(_("in stock"), default=0)
    is_active = models.BooleanField(_("published"), default=True)
    is_featured = models.BooleanField(_("popular"), default=False)
    is_new = models.BooleanField(_("new arrival"), default=False)
    warranty_months = models.PositiveSmallIntegerField(_("warranty, months"), default=12)
    # Machine-readable attributes used by filters and the PC configurator,
    # e.g. {"socket": "AM5", "tdp": 120, "memory_type": "DDR5"}
    compat = models.JSONField(_("compatibility attributes"), default=dict, blank=True)
    power_draw = models.PositiveIntegerField(_("power draw, W"), default=0)
    model_3d = models.FileField(
        _("3D model (GLB/GLTF)"), upload_to="models3d/", blank=True, validators=[validate_model_3d]
    )
    accent_color = models.CharField(_("accent color"), max_length=7, default="#7fd1a1")
    rating = models.DecimalField(_("rating"), max_digits=3, decimal_places=2, default=0)
    reviews_count = models.PositiveIntegerField(_("reviews"), default=0)
    sales_count = models.PositiveIntegerField(_("sold"), default=0)

    short_description = TranslatedField("short_description")
    description = TranslatedField("description")

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("product")
        verbose_name_plural = _("products")
        indexes = [
            models.Index(fields=["is_active", "category"]),
            models.Index(fields=["price"]),
            models.Index(fields=["-sales_count"]),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:product", args=[self.slug])

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def low_stock(self):
        return 0 < self.stock <= 3

    @property
    def is_special(self):
        return bool(self.old_price and self.old_price > self.price)

    @property
    def discount_percent(self):
        if not self.is_special:
            return 0
        return int(round((1 - self.price / self.old_price) * 100))

    @property
    def main_image(self):
        images = list(self.images.all())
        return images[0] if images else None

    @property
    def illustration(self):
        return self.category.illustration

    def recalc_rating(self):
        agg = self.reviews.filter(is_approved=True).aggregate(avg=Avg("rating"), cnt=Count("id"))
        self.rating = round(agg["avg"] or 0, 2)
        self.reviews_count = agg["cnt"]
        self.save(update_fields=["rating", "reviews_count"])


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(_("image"), upload_to="products/%Y/%m/", validators=[validate_product_image])
    alt = models.CharField(_("alt text"), max_length=200, blank=True)
    sort_order = models.PositiveIntegerField(_("order"), default=0)
    is_render = models.BooleanField(
        _("3D render"), default=False,
        help_text=_("Generated studio render; replaced automatically when real photos are uploaded."),
    )

    class Meta:
        ordering = ["is_render", "sort_order", "id"]
        verbose_name = _("product image")
        verbose_name_plural = _("product images")

    def __str__(self):
        return self.alt or f"Image of {self.product}"


class ProductSpecification(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="specs")
    name_tg = models.CharField(_("name (Tajik)"), max_length=120)
    name_ru = models.CharField(_("name (Russian)"), max_length=120)
    name_en = models.CharField(_("name (English)"), max_length=120)
    value_tg = models.CharField(_("value (Tajik)"), max_length=200, blank=True)
    value_ru = models.CharField(_("value (Russian)"), max_length=200, blank=True)
    value_en = models.CharField(_("value (English)"), max_length=200)
    sort_order = models.PositiveIntegerField(_("order"), default=0)

    name = TranslatedField("name")
    value = TranslatedField("value")

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = _("specification")
        verbose_name_plural = _("specifications")

    def __str__(self):
        return f"{self.name}: {self.value}"


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorites")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="favorited_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["user", "product"], name="unique_favorite")]
        verbose_name = _("favorite")
        verbose_name_plural = _("favorites")


class Review(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField(_("rating"), validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField(_("review"), max_length=2000)
    is_verified_purchase = models.BooleanField(_("verified purchase"), default=False)
    is_approved = models.BooleanField(_("approved"), default=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["user", "product"], name="unique_review_per_user")]
        verbose_name = _("review")
        verbose_name_plural = _("reviews")

    def __str__(self):
        return f"{self.product} — {self.rating}"
