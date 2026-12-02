"""Helpers for multilingual database content (tg / ru / en).

Translatable model fields are stored as separate columns
(``name_tg``, ``name_ru``, ``name_en``).  ``TranslatedField`` is a
descriptor that returns the value for the active language, falling back
to Tajik → Russian → English when a translation is missing.
"""
from django.conf import settings
from django.utils.translation import get_language

LANG_CODES = [code for code, _ in settings.LANGUAGES]


def current_lang() -> str:
    lang = (get_language() or settings.LANGUAGE_CODE)[:2]
    return lang if lang in LANG_CODES else settings.LANGUAGE_CODE


class TranslatedField:
    def __init__(self, base: str):
        self.base = base

    def __get__(self, obj, owner=None):
        if obj is None:
            return self
        lang = current_lang()
        order = [lang] + [c for c in ("tg", "ru", "en") if c != lang]
        for code in order:
            value = getattr(obj, f"{self.base}_{code}", "")
            if value:
                return value
        return ""


def translated_lookups(base: str):
    """Return the list of column names for a translatable field."""
    return [f"{base}_{code}" for code in LANG_CODES]
