"""Populate the database with demo catalog data.

    python manage.py seed_demo                 # cities, categories, brands, products
    python manage.py seed_demo --staff         # + admin / manager / courier accounts
    python manage.py seed_demo --reset         # wipe catalog first (orders are kept only if no FK conflicts)

Bank details are taken from STORE_BANK_* environment variables, if set.
"""
import secrets

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from apps.catalog import demo_data as D
from apps.catalog.models import Brand, Category, Product, ProductSpecification
from apps.core import roles
from apps.core.models import City


class Command(BaseCommand):
    help = "Seed demo data (cities, categories, brands, products, optional staff users)."

    def add_arguments(self, parser):
        parser.add_argument("--staff", action="store_true", help="Create demo admin/manager/courier accounts")
        parser.add_argument("--password", default="", help="Password for demo staff accounts")
        parser.add_argument("--reset", action="store_true", help="Delete existing products before seeding")

    @transaction.atomic
    def handle(self, *args, **opts):
        roles.ensure_groups()
        self._cities()
        cats = self._categories()
        brands = {name: Brand.objects.update_or_create(slug=slugify(name.replace("!", "")) or "brand",
                                                       defaults={"name": name, "country": country})[0]
                  for name, country in D.BRANDS.items()}
        if opts["reset"]:
            Product.objects.filter(order_items__isnull=True, build_items__isnull=True).delete()
        created = 0
        for i, data in enumerate(D.PRODUCTS):
            created += self._product(i, data, cats, brands)
        self._bank()
        self._renders()
        self.stdout.write(self.style.SUCCESS(
            f"Cities: {City.objects.count()}, categories: {len(cats)}, brands: {len(brands)}, "
            f"products: {Product.objects.count()} ({created} new)"))
        if opts["staff"]:
            self._staff(opts["password"])

    def _cities(self):
        for i, (tg, ru, en, region, cost, days) in enumerate(D.CITIES):
            City.objects.update_or_create(name_en=en, defaults={
                "name_tg": tg, "name_ru": ru, "region": region, "delivery_cost": cost, "delivery_days": days,
                "sort_order": i})

    def _categories(self):
        cats = {}
        for i, (slug, kind, group, icon, tg, ru, en) in enumerate(D.CATEGORIES):
            dtg, dru, den = D.CATEGORY_DESCRIPTIONS.get(kind, ("", "", ""))
            cats[kind], _ = Category.objects.update_or_create(slug=slug, defaults={
                "kind": kind, "group": group, "icon": icon, "name_tg": tg, "name_ru": ru, "name_en": en,
                "description_tg": dtg, "description_ru": dru, "description_en": den, "sort_order": i})
        return cats

    def _product(self, index, d, cats, brands):
        slug = slugify(d["name"].replace("×", "x").replace("·", "-"))[:200]
        sku = f"TS-{d['kind'][:3].upper()}-{index + 1:04d}"
        short = d.get("short") or ("", "", "")
        desc = D.DESCRIPTIONS.get(d["kind"], ("{name}", "{name}", "{name}"))
        warranty = 24 if d["kind"] in ("gaming_pc", "office_pc", "workstation") else 12
        if d["kind"] in ("cpu", "ssd", "psu"):
            warranty = 36
        product, created = Product.objects.update_or_create(slug=slug, defaults={
            "category": cats[d["kind"]], "brand": brands[d["brand"]], "name": d["name"], "sku": sku,
            "price": d["price"], "old_price": d["old"], "stock": d["stock"], "is_featured": d["featured"],
            "is_new": d["new"], "compat": d["compat"], "power_draw": d["power"], "accent_color": d["color"],
            "warranty_months": warranty,
            "short_description_tg": short[0], "short_description_ru": short[1], "short_description_en": short[2],
            "description_tg": desc[0].format(name=d["name"]), "description_ru": desc[1].format(name=d["name"]),
            "description_en": desc[2].format(name=d["name"]),
        })
        product.specs.all().delete()
        specs = []
        for order, (key, value) in enumerate(d["specs"]):
            tg, ru, en = D.SPEC_LABELS[key]
            if isinstance(value, tuple):
                vtg, vru, ven = value
            else:
                vtg = vru = ven = value
            specs.append(ProductSpecification(product=product, name_tg=tg, name_ru=ru, name_en=en, value_tg=vtg,
                                              value_ru=vru, value_en=ven, sort_order=order))
        tg, ru, en = D.SPEC_LABELS["warranty"]
        specs.append(ProductSpecification(product=product, name_tg=tg, name_ru=ru, name_en=en,
                                          value_tg=f"{warranty} моҳ", value_ru=f"{warranty} мес.",
                                          value_en=f"{warranty} months", sort_order=99))
        ProductSpecification.objects.bulk_create(specs)
        return int(created)

    def _renders(self):
        """Attach the bundled studio renders (demo_media/products) if present."""
        from django.conf import settings

        from apps.catalog.management.commands.import_product_renders import import_renders
        from apps.catalog.models import ProductImage

        directory = settings.BASE_DIR / "demo_media" / "products"
        missing = Product.objects.exclude(images__is_render=True).exists() or not ProductImage.objects.exists()
        if directory.is_dir() and missing:
            import_renders(directory, self.stdout, replace=False)

    def _bank(self):
        import os

        from apps.payments.models import BankAccount

        name = os.environ.get("STORE_BANK_NAME")
        recipient = os.environ.get("STORE_BANK_RECIPIENT")
        if not (name and recipient) or BankAccount.objects.filter(bank_name=name).exists():
            return
        BankAccount.objects.create(
            bank_name=name, recipient=recipient, card_number=os.environ.get("STORE_BANK_CARD", ""),
            account_number=os.environ.get("STORE_BANK_ACCOUNT", ""), phone=os.environ.get("STORE_BANK_PHONE", ""),
            instructions_tg="Дар шарҳи интиқол рақами фармоишро нишон диҳед.",
            instructions_ru="В комментарии к переводу укажите номер заказа.",
            instructions_en="Put the order number in the transfer comment.",
        )
        self.stdout.write("Bank details created from STORE_BANK_* variables.")

    def _staff(self, password):
        User = get_user_model()
        password = password or secrets.token_urlsafe(10)
        accounts = [("admin@techstore.tj", "Admin", roles.ADMIN), ("manager@techstore.tj", "Manager", roles.MANAGER),
                    ("courier@techstore.tj", "Courier", roles.COURIER)]
        for email, first, role in accounts:
            user, created = User.objects.get_or_create(email=email, defaults={"first_name": first,
                                                                              "last_name": "TECHSTORE"})
            if created:
                user.set_password(password)
            if role == roles.ADMIN:
                user.is_superuser = user.is_staff = True
            user.save()
            user.groups.add(Group.objects.get(name=roles.GROUP_NAMES[role]))
            state = "created" if created else "exists (password unchanged)"
            self.stdout.write(f"  {role:8} {email}  {state}")
        self.stdout.write(self.style.WARNING(f"Password for new demo staff accounts: {password}"))
