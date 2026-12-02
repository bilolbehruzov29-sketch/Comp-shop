"""Pluggable SMS providers configured via environment variables.

SMS_BACKEND:
  ``none``    — disabled. ``is_configured`` is False and the UI tells the
                user that SMS is unavailable (nothing is pretended).
  ``twilio``  — Twilio Programmable Messaging REST API.
  ``osonsms`` — OsonSMS (Tajikistan) HTTP API.
  ``console`` — development only (requires DEBUG=True). The message is
                written to the server log; the UI explicitly states that no
                real SMS was sent.
  ``locmem``  — used by the test-suite; stores messages in ``outbox``.
"""
import hashlib
import logging
import uuid

import requests
from django.conf import settings

logger = logging.getLogger("techstore.sms")


class SMSError(Exception):
    pass


class BaseSMSBackend:
    name = "base"
    simulated = False

    @property
    def is_configured(self) -> bool:
        return False

    def send(self, phone: str, text: str) -> str:
        raise NotImplementedError


class DisabledBackend(BaseSMSBackend):
    name = "none"

    def send(self, phone, text):
        raise SMSError("SMS provider is not configured")


class ConsoleBackend(BaseSMSBackend):
    name = "console"
    simulated = True

    @property
    def is_configured(self):
        return bool(settings.DEBUG)

    def send(self, phone, text):
        if not settings.DEBUG:
            raise SMSError("Console SMS backend is allowed only in DEBUG mode")
        logger.warning("[DEV SMS — NOT SENT] to %s: %s", phone, text)
        print(f"\n[DEV SMS — NOT SENT] to {phone}: {text}\n", flush=True)
        return "console"


outbox: list[dict] = []


class LocmemBackend(BaseSMSBackend):
    name = "locmem"
    simulated = True

    @property
    def is_configured(self):
        return True

    def send(self, phone, text):
        outbox.append({"phone": phone, "text": text})
        return f"locmem-{len(outbox)}"


class TwilioBackend(BaseSMSBackend):
    name = "twilio"

    @property
    def is_configured(self):
        return bool(settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_FROM_NUMBER)

    def send(self, phone, text):
        url = f"https://api.twilio.com/2010-04-01/Accounts/{settings.TWILIO_ACCOUNT_SID}/Messages.json"
        try:
            resp = requests.post(
                url,
                data={"To": phone, "From": settings.TWILIO_FROM_NUMBER, "Body": text},
                auth=(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN),
                timeout=15,
            )
        except requests.RequestException as exc:
            raise SMSError("provider unreachable") from exc
        if resp.status_code >= 300:
            logger.error("Twilio error %s: %s", resp.status_code, resp.text[:300])
            raise SMSError(f"provider error {resp.status_code}")
        return resp.json().get("sid", "")


class OsonSMSBackend(BaseSMSBackend):
    """OsonSMS: str_hash = sha256(txn_id;login;sender;phone;hash)."""

    name = "osonsms"

    @property
    def is_configured(self):
        return bool(settings.OSONSMS_LOGIN and settings.OSONSMS_HASH and settings.OSONSMS_SENDER)

    def send(self, phone, text):
        txn_id = uuid.uuid4().hex
        number = phone.lstrip("+")
        raw = ";".join([txn_id, settings.OSONSMS_LOGIN, settings.OSONSMS_SENDER, number, settings.OSONSMS_HASH])
        params = {
            "from": settings.OSONSMS_SENDER,
            "phone_number": number,
            "msg": text,
            "login": settings.OSONSMS_LOGIN,
            "str_hash": hashlib.sha256(raw.encode()).hexdigest(),
            "txn_id": txn_id,
        }
        try:
            resp = requests.get(settings.OSONSMS_API_URL, params=params, timeout=15)
        except requests.RequestException as exc:
            raise SMSError("provider unreachable") from exc
        if resp.status_code >= 300:
            logger.error("OsonSMS error %s: %s", resp.status_code, resp.text[:300])
            raise SMSError(f"provider error {resp.status_code}")
        return txn_id


BACKENDS = {
    "none": DisabledBackend,
    "console": ConsoleBackend,
    "locmem": LocmemBackend,
    "twilio": TwilioBackend,
    "osonsms": OsonSMSBackend,
}


def get_sms_backend() -> BaseSMSBackend:
    cls = BACKENDS.get((settings.SMS_BACKEND or "none").lower(), DisabledBackend)
    return cls()
