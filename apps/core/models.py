from django.db import models
from django.utils.translation import gettext_lazy as _

from .i18n import TranslatedField


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(_("created"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated"), auto_now=True)

    class Meta:
        abstract = True


class Region(models.TextChoices):
    DUSHANBE = "dushanbe", _("Dushanbe")
    SUGHD = "sughd", _("Sughd region")
    KHATLON = "khatlon", _("Khatlon region")
    RRS = "rrs", _("Districts of Republican Subordination")
    GBAO = "gbao", _("Gorno-Badakhshan Autonomous Region")


class City(models.Model):
    """Delivery city in Tajikistan with its delivery tariff."""

    name_tg = models.CharField(_("name (Tajik)"), max_length=100)
    name_ru = models.CharField(_("name (Russian)"), max_length=100)
    name_en = models.CharField(_("name (English)"), max_length=100)
    region = models.CharField(_("region"), max_length=20, choices=Region.choices)
    delivery_cost = models.DecimalField(_("delivery cost, TJS"), max_digits=10, decimal_places=2, default=0)
    delivery_days = models.CharField(_("delivery time"), max_length=20, default="1-2")
    is_active = models.BooleanField(_("active"), default=True)
    sort_order = models.PositiveIntegerField(_("order"), default=0)

    name = TranslatedField("name")

    class Meta:
        ordering = ["sort_order", "name_ru"]
        verbose_name = _("city")
        verbose_name_plural = _("cities")

    def __str__(self):
        return self.name
