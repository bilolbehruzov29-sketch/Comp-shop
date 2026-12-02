from django.conf import settings

from .roles import user_roles


def site(request):
    theme = request.COOKIES.get("theme", "dark")
    if theme not in ("dark", "light"):
        theme = "dark"
    from apps.accounts.models import ACCENT_SWATCHES, ACCENTS

    accent = request.COOKIES.get("accent")
    profile = getattr(request.user, "profile", None) if request.user.is_authenticated else None
    if accent not in ACCENT_SWATCHES:
        accent = getattr(profile, "accent", None) or "sand"
    if "theme" not in request.COOKIES and profile is not None:
        theme = profile.theme
    roles = user_roles(getattr(request, "user", None))
    unread = 0
    if request.user.is_authenticated:
        unread = request.user.notifications.filter(is_read=False).count()
    from apps.catalog.models import Category

    nav_categories = list(Category.objects.filter(is_active=True))
    return {
        "nav_categories": nav_categories,
        "nav_components": [c for c in nav_categories if c.group == "components"],
        "nav_ready": [c for c in nav_categories if c.group == "ready"],
        "STORE_NAME": settings.STORE_NAME,
        "STORE_PHONE": settings.STORE_PHONE,
        "STORE_EMAIL": settings.STORE_EMAIL,
        "STORE_ADDRESS": settings.STORE_ADDRESS,
        "theme": theme,
        "accent": accent,
        "accents": [(k, label, ACCENT_SWATCHES[k]) for k, label in ACCENTS],
        "staff_roles": roles,
        "unread_notifications": unread,
        "google_enabled": bool(settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET),
    }
