from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.core.models import City, TimeStampedModel


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self._create_user(email, password, **extra)


class User(AbstractUser):
    """Customer / staff account. Email is the login."""

    username = None
    email = models.EmailField(_("email address"), unique=True)
    phone = models.CharField(_("phone"), max_length=16, blank=True)
    phone_verified = models.BooleanField(_("phone verified"), default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")
        ordering = ["-date_joined"]

    def __str__(self):
        return self.get_full_name() or self.email

    @property
    def display_name(self):
        return self.get_full_name() or self.email.split("@")[0]


# Site colour schemes: key, label, swatch colour
ACCENTS = [
    ("sand", _("Sand")),
    ("blue", _("Blue")),
    ("pink", _("Pink")),
    ("red", _("Red")),
    ("purple", _("Purple")),
    ("orange", _("Orange")),
    ("green", _("Green")),
    ("cyan", _("Turquoise")),
    ("mono", _("Monochrome")),
]
ACCENT_SWATCHES = {"sand": "#d8c3a0", "blue": "#7aa7ff", "pink": "#ff8fc7", "red": "#ff6b6b", "purple": "#b79cff",
                   "orange": "#ffb066", "green": "#5fd39c", "cyan": "#5ad1e6", "mono": "#e8e6e1"}


class UserProfile(TimeStampedModel):
    class Theme(models.TextChoices):
        DARK = "dark", _("Dark")
        LIGHT = "light", _("Light")

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    language = models.CharField(_("language"), max_length=5, choices=settings.LANGUAGES, default="tg")
    theme = models.CharField(_("theme"), max_length=10, choices=Theme.choices, default=Theme.DARK)
    accent = models.CharField(_("colour scheme"), max_length=10, choices=ACCENTS, default="sand")
    birth_date = models.DateField(_("date of birth"), null=True, blank=True)
    notify_email = models.BooleanField(_("email notifications"), default=True)
    notify_sms = models.BooleanField(_("SMS notifications"), default=True)

    class Meta:
        verbose_name = _("user profile")
        verbose_name_plural = _("user profiles")

    def __str__(self):
        return f"Profile of {self.user}"


class Address(TimeStampedModel):
    """Delivery address in Tajikistan."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="addresses")
    label = models.CharField(_("label"), max_length=50, blank=True, help_text=_("e.g. Home, Office"))
    recipient = models.CharField(_("recipient"), max_length=150)
    phone = models.CharField(_("phone"), max_length=16)
    city = models.ForeignKey(City, on_delete=models.PROTECT, verbose_name=_("city"))
    district = models.CharField(_("district / microdistrict"), max_length=100, blank=True)
    street = models.CharField(_("street, house"), max_length=200)
    apartment = models.CharField(_("apartment / office"), max_length=50, blank=True)
    landmark = models.CharField(_("landmark"), max_length=200, blank=True)
    is_default = models.BooleanField(_("default address"), default=False)

    class Meta:
        ordering = ["-is_default", "-updated_at"]
        verbose_name = _("address")
        verbose_name_plural = _("addresses")

    def __str__(self):
        return self.one_line()

    def one_line(self):
        parts = [str(self.city), self.district, self.street]
        if self.apartment:
            parts.append(self.apartment)
        return ", ".join(p for p in parts if p)

    def save(self, *args, **kwargs):
        if self.is_default:
            Address.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        elif not Address.objects.filter(user=self.user).exclude(pk=self.pk).exists():
            self.is_default = True
        super().save(*args, **kwargs)


class PhoneVerification(models.Model):
    """A one-time SMS code. Only an HMAC of the code is stored."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="phone_verifications")
    phone = models.CharField(max_length=16, db_index=True)
    code_hash = models.CharField(max_length=128)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    is_used = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("phone verification")
        verbose_name_plural = _("phone verifications")

    def __str__(self):
        return f"{self.phone} @ {self.created_at:%Y-%m-%d %H:%M}"

    @property
    def is_expired(self):
        return timezone.now() >= self.expires_at
