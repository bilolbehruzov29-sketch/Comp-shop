"""Notification dispatch: in-site + email + SMS (via pluggable providers).

Messages are rendered in the recipient's preferred language.
"""
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.utils import translation
from django.utils.translation import gettext as _

from .models import Notification
from .sms import SMSError, get_sms_backend

logger = logging.getLogger("techstore.notifications")


def _user_language(user):
    profile = getattr(user, "profile", None)
    return getattr(profile, "language", None) or settings.LANGUAGE_CODE


def _build(kind, ctx):
    order = ctx.get("order")
    num = getattr(order, "number", "")
    if kind == Notification.Kind.REGISTRATION:
        return _("Welcome to %(store)s!") % {"store": settings.STORE_NAME}, _(
            "Your account has been created. Build your dream PC in our 3D configurator."
        )
    if kind == Notification.Kind.PHONE:
        return _("Phone number confirmed"), _("Your phone number has been successfully verified.")
    if kind == Notification.Kind.ORDER_CREATED:
        return _("Order %(num)s placed") % {"num": num}, _(
            "Thank you! Your order %(num)s has been placed. Total: %(total)s TJS."
        ) % {"num": num, "total": order.total}
    if kind == Notification.Kind.PAYMENT_CONFIRMED:
        return _("Payment confirmed"), _("Payment for order %(num)s has been confirmed.") % {"num": num}
    if kind == Notification.Kind.PAYMENT_REJECTED:
        return _("Payment not confirmed"), _(
            "We could not confirm the payment for order %(num)s. Comment: %(c)s"
        ) % {"num": num, "c": ctx.get("comment") or "—"}
    if kind == Notification.Kind.ORDER_SHIPPED:
        return _("Order %(num)s is on its way") % {"num": num}, _(
            "Your order %(num)s has been handed to the courier."
        ) % {"num": num}
    if kind == Notification.Kind.ORDER_DELIVERED:
        return _("Order %(num)s delivered") % {"num": num}, _(
            "Your order %(num)s has been delivered. Thank you for shopping with us!"
        ) % {"num": num}
    # generic status change
    return _("Order %(num)s: status updated") % {"num": num}, _(
        "New status of order %(num)s: %(status)s."
    ) % {"num": num, "status": order.get_status_display() if order else ""}


def notify(user, kind, *, link="", sms=False, **ctx):
    """Create an in-site notification and send email/SMS according to user preferences."""
    if user is None:
        return None
    with translation.override(_user_language(user)):
        title, message = _build(kind, ctx)
    note = Notification.objects.create(user=user, kind=kind, title=title, message=message, link=link)
    profile = getattr(user, "profile", None)

    if user.email and (profile is None or profile.notify_email):
        try:
            send_mail(f"{settings.STORE_NAME}: {title}", message, settings.DEFAULT_FROM_EMAIL, [user.email])
            note.sent_email = True
        except Exception:  # pragma: no cover - SMTP failures must not break checkout
            logger.exception("Email notification failed")

    if sms and user.phone and user.phone_verified and (profile is None or profile.notify_sms):
        backend = get_sms_backend()
        if backend.is_configured and not backend.simulated:
            try:
                backend.send(user.phone, f"{settings.STORE_NAME}: {message}")
                note.sent_sms = True
            except SMSError:
                logger.exception("SMS notification failed")
    if note.sent_email or note.sent_sms:
        note.save(update_fields=["sent_email", "sent_sms"])
    return note
