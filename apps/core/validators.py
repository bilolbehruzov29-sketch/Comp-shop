"""Validation of uploaded files and phone numbers."""
import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from PIL import Image, UnidentifiedImageError

ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_IMAGE_PIXELS = 40_000_000  # protects against decompression bombs


def _extension(name: str) -> str:
    name = (name or "").lower()
    return name[name.rfind("."):] if "." in name else ""


def _check_size(upload, max_mb: int):
    if upload.size > max_mb * 1024 * 1024:
        raise ValidationError(
            _("The file is too large. Maximum size is %(mb)s MB."), params={"mb": max_mb}, code="file_too_large"
        )


def _verify_image(upload):
    try:
        upload.seek(0)
        with Image.open(upload) as img:
            fmt = img.format
            width, height = img.size
            img.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
        raise ValidationError(_("The file is not a valid image."), code="invalid_image")
    finally:
        upload.seek(0)
    if fmt not in ALLOWED_IMAGE_FORMATS:
        raise ValidationError(_("Allowed image formats: JPG, PNG, WEBP."), code="invalid_format")
    if width * height > MAX_IMAGE_PIXELS:
        raise ValidationError(_("The image resolution is too large."), code="too_many_pixels")


def validate_product_image(upload):
    _check_size(upload, settings.PRODUCT_IMAGE_MAX_UPLOAD_MB)
    if _extension(upload.name) not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(_("Allowed image formats: JPG, PNG, WEBP."), code="invalid_extension")
    _verify_image(upload)


def validate_receipt_file(upload):
    """Receipt: photo/screenshot (JPG, PNG, WEBP) or PDF, limited size."""
    _check_size(upload, settings.RECEIPT_MAX_UPLOAD_MB)
    ext = _extension(upload.name)
    if ext == ".pdf":
        upload.seek(0)
        head = upload.read(5)
        upload.seek(0)
        if head != b"%PDF-":
            raise ValidationError(_("The file is not a valid PDF document."), code="invalid_pdf")
        return
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(_("Upload a JPG, PNG, WEBP image or a PDF file."), code="invalid_extension")
    _verify_image(upload)


def validate_model_3d(upload):
    _check_size(upload, settings.MODEL_3D_MAX_UPLOAD_MB)
    ext = _extension(upload.name)
    upload.seek(0)
    head = upload.read(4)
    upload.seek(0)
    if ext == ".glb" and head == b"glTF":
        return
    if ext == ".gltf" and head[:1] in (b"{", b" ", b"\n"):
        return
    raise ValidationError(_("Upload a GLB or GLTF 3D model."), code="invalid_model")


# --- Phone numbers (Tajikistan, +992) ------------------------------------
TJ_PHONE_RE = re.compile(r"^\+992\d{9}$")


def normalize_phone(raw: str) -> str:
    """Normalize to E.164 ``+992XXXXXXXXX``. Accepts local 9-digit numbers."""
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 9:
        digits = "992" + digits
    if digits.startswith("00992"):
        digits = digits[2:]
    return "+" + digits if digits else ""


def validate_tj_phone(value: str):
    if not TJ_PHONE_RE.match(normalize_phone(value)):
        raise ValidationError(
            _("Enter a valid Tajikistan phone number, e.g. +992 90 123 4567."), code="invalid_phone"
        )


def format_phone(value: str) -> str:
    v = normalize_phone(value)
    if TJ_PHONE_RE.match(v):
        return f"{v[:4]} {v[4:6]} {v[6:9]} {v[9:]}"
    return value
