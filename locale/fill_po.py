"""Fill locale/{ru,tg}/LC_MESSAGES/django.po from translations_*.py.

Usage (after `python manage.py makemessages -l tg -l ru -l en`):
    python locale/fill_po.py && python manage.py compilemessages
"""
import importlib.util
import pathlib
import sys

import polib

HERE = pathlib.Path(__file__).resolve().parent
T, P = {}, {}
for part in sorted(HERE.glob("translations_*.py")):
    spec = importlib.util.spec_from_file_location(part.stem, part)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    T.update(getattr(mod, "T", {}))
    P.update(getattr(mod, "P", {}))

HEADERS = {
    "ru": "nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);",
    "tg": "nplurals=2; plural=(n != 1);",
    "en": "nplurals=2; plural=(n != 1);",
}
missing = []
for idx, lang in enumerate(("ru", "tg")):
    path = HERE / lang / "LC_MESSAGES" / "django.po"
    po = polib.pofile(str(path))
    po.metadata["Plural-Forms"] = HEADERS[lang]
    po.metadata["Language"] = lang
    po.metadata["Content-Type"] = "text/plain; charset=UTF-8"
    for entry in po:
        if entry.obsolete:
            continue
        if entry.msgid_plural:
            if entry.msgid in P:
                for i, form in enumerate(P[entry.msgid][idx]):
                    entry.msgstr_plural[i] = form
            elif lang == "ru":
                missing.append(entry.msgid)
        elif entry.msgid in T:
            entry.msgstr = T[entry.msgid][idx]
        elif lang == "ru":
            missing.append(entry.msgid)
        if "fuzzy" in entry.flags:
            entry.flags.remove("fuzzy")
    po.save(str(path))

en = polib.pofile(str(HERE / "en" / "LC_MESSAGES" / "django.po"))
en.metadata["Plural-Forms"] = HEADERS["en"]
en.metadata["Content-Type"] = "text/plain; charset=UTF-8"
en.save()

if missing:
    print(f"{len(missing)} untranslated strings:")
    for m in missing:
        print("  -", m)
    sys.exit(1)
print("All strings translated.")
