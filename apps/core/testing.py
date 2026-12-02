"""Factories shared by the test-suite."""
import io
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from apps.catalog.models import Brand, Category, Product
from apps.core import roles
from apps.core.models import City

User = get_user_model()
_counter = {"n": 0}


def _next():
    _counter["n"] += 1
    return _counter["n"]


def make_user(email=None, password="Str0ng-pass!", role=None, **extra):
    email = email or f"user{_next()}@example.com"
    user = User.objects.create_user(email=email, password=password, **extra)
    if role:
        roles.ensure_groups()
        user.groups.add(Group.objects.get(name=roles.GROUP_NAMES[role]))
    return user


def make_city(**kw):
    defaults = dict(name_tg="Душанбе", name_ru="Душанбе", name_en="Dushanbe", region="dushanbe",
                    delivery_cost=Decimal("30"))
    defaults.update(kw)
    return City.objects.create(**defaults)


def category(kind, group="components"):
    cat, _ = Category.objects.get_or_create(
        slug=f"cat-{kind}", defaults=dict(kind=kind, group=group, name_tg=kind, name_ru=kind, name_en=kind))
    return cat


def make_product(kind="cpu", price="1000", stock=10, compat=None, power=0, name=None, **kw):
    brand, _ = Brand.objects.get_or_create(slug="brand", defaults={"name": "Brand"})
    n = _next()
    return Product.objects.create(
        category=category(kind), brand=brand, name=name or f"{kind.upper()} {n}", slug=f"{kind}-{n}",
        sku=f"SKU-{n}", price=Decimal(price), stock=stock, compat=compat or {}, power_draw=power, **kw)


def pc_parts(**overrides):
    """A compatible AM5 build. Returns dict slot -> Product."""
    parts = {
        "cpu": make_product("cpu", "2450", compat={"socket": "AM5", "tdp": 65, "igpu": True, "box_cooler": True},
                            power=88),
        "motherboard": make_product("motherboard", "2090", compat={"socket": "AM5", "memory_type": "DDR5",
                                                                  "form_factor": "mATX", "ram_slots": 4,
                                                                  "m2_slots": 2, "max_ram_gb": 192}, power=45),
        "ram": make_product("ram", "1290", compat={"memory_type": "DDR5", "modules": 2, "capacity_gb": 32}, power=6),
        "gpu": make_product("gpu", "7490", compat={"length_mm": 261, "tdp": 220, "recommended_psu": 650}, power=220),
        "ssd": make_product("ssd", "1390", compat={"interface": "nvme"}, power=7),
        "psu": make_product("psu", "1290", compat={"wattage": 750}),
        "case": make_product("case", "1190", compat={"form_factors": ["ATX", "mATX", "ITX"], "max_gpu_length": 365,
                                                     "max_cooler_height": 165, "radiators": [240, 280]}),
        "cooler": make_product("cooler", "450", compat={"type": "air", "sockets": ["AM4", "AM5", "LGA1700"],
                                                        "tdp_rating": 245, "height_mm": 155}, power=5),
    }
    parts.update(overrides)
    return parts


def ids(parts):
    return {slot: p.pk for slot, p in parts.items() if p is not None}


def png_upload(name="receipt.png", size=(40, 40)):
    buf = io.BytesIO()
    Image.new("RGB", size, (200, 180, 150)).save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")
