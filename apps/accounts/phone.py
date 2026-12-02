"""SMS phone verification service.

* 6-digit codes generated with ``secrets``;
* only an HMAC-SHA256 (keyed with SECRET_KEY) of the code is stored;
* limited lifetime, limited attempts, resend cooldown and hourly quota
  per user, per phone number and per IP address.
"""
import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.notifications.sms import SMSError, get_sms_backend

from .models import PhoneVerification


class VerificationError(Exception):
    pass


@dataclass
class SendResult:
    verification: PhoneVerification
    delivered_via: str  # backend name
    simulated: bool  # True for the DEBUG console backend — no SMS was sent


def _hash_code(phone: str, code: str) -> str:
    msg = f"{phone}:{code}".encode()
    return hmac.new(settings.SECRET_KEY.encode(), msg, hashlib.sha256).hexdigest()


def generate_code() -> str:
    return f"{secrets.randbelow(10**6):06d}"


def seconds_until_resend(user) -> int:
    last = PhoneVerification.objects.filter(user=user).first()
    if not last:
        return 0
    wait = settings.PHONE_CODE_RESEND_SECONDS - (timezone.now() - last.created_at).total_seconds()
    return max(0, int(wait + 0.999))


def send_code(user, phone: str, ip: str | None = None) -> SendResult:
    backend = get_sms_backend()
    if not backend.is_configured:
        raise VerificationError(_("SMS service is not connected yet. Please try again later or contact support."))

    now = timezone.now()
    hour_ago = now - timedelta(hours=1)
    wait = seconds_until_resend(user)
    if wait:
        raise VerificationError(_("Please wait %(sec)s seconds before requesting a new code.") % {"sec": wait})
    limit = settings.PHONE_CODE_MAX_PER_HOUR
    recent = PhoneVerification.objects.filter(created_at__gte=hour_ago)
    if (
        recent.filter(user=user).count() >= limit
        or recent.filter(phone=phone).count() >= limit
        or (ip and recent.filter(ip_address=ip).count() >= limit * 2)
    ):
        raise VerificationError(_("Too many code requests. Please try again in an hour."))

    code = generate_code()
    with transaction.atomic():
        # invalidate previous active codes
        PhoneVerification.objects.filter(user=user, is_used=False).update(is_used=True)
        verification = PhoneVerification.objects.create(
            user=user,
            phone=phone,
            code_hash=_hash_code(phone, code),
            expires_at=now + timedelta(seconds=settings.PHONE_CODE_TTL_SECONDS),
            ip_address=ip,
        )
    text = _("%(store)s verification code: %(code)s. Do not share it with anyone.") % {
        "store": settings.STORE_NAME,
        "code": code,
    }
    try:
        backend.send(phone, text)
    except SMSError as exc:
        verification.is_used = True
        verification.save(update_fields=["is_used"])
        raise VerificationError(_("Could not send SMS: %(err)s") % {"err": exc}) from exc
    return SendResult(verification, backend.name, backend.simulated)


def verify_code(user, code: str) -> bool:
    """Check a code. Failed attempts are committed *before* the error is
    raised, so the attempt counter cannot be bypassed by a rollback."""
    code = (code or "").strip()
    error = None
    with transaction.atomic():
        verification = (
            PhoneVerification.objects.select_for_update().filter(user=user, is_used=False).order_by("-created_at").first()
        )
        if verification is None:
            error = _("No active code. Request a new code.")
        elif verification.is_expired:
            verification.is_used = True
            verification.save(update_fields=["is_used"])
            error = _("The code has expired. Request a new code.")
        elif verification.attempts >= settings.PHONE_CODE_MAX_ATTEMPTS:
            verification.is_used = True
            verification.save(update_fields=["is_used"])
            error = _("Too many wrong attempts. Request a new code.")
        else:
            verification.attempts += 1
            ok = len(code) == 6 and code.isdigit() and hmac.compare_digest(
                verification.code_hash, _hash_code(verification.phone, code)
            )
            if ok:
                verification.is_used = True
                verification.save(update_fields=["attempts", "is_used"])
                user.phone = verification.phone
                user.phone_verified = True
                user.save(update_fields=["phone", "phone_verified"])
            else:
                left = settings.PHONE_CODE_MAX_ATTEMPTS - verification.attempts
                if left <= 0:
                    verification.is_used = True
                    error = _("Too many wrong attempts. Request a new code.")
                else:
                    error = _("Wrong code. Attempts left: %(n)s.") % {"n": left}
                verification.save(update_fields=["attempts", "is_used"])
    if error:
        raise VerificationError(error)
    return True
