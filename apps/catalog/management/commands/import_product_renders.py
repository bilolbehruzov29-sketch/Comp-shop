"""Attach studio renders (<slug>-<n>.webp) to products as ProductImage(is_render=True).

    python manage.py import_product_renders demo_media/products

Real (uploaded) photos are never touched; products that already have real
photos keep them first in the gallery.
"""
import pathlib
import re

from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import Product, ProductImage

NAME_RE = re.compile(r"^(?P<slug>.+)-(?P<n>\d+)\.webp$")


def import_renders(directory, stdout=None, replace=True):
    directory = pathlib.Path(directory)
    if not directory.is_dir():
        return 0
    by_slug = {}
    for f in sorted(directory.glob("*.webp")):
        m = NAME_RE.match(f.name)
        if m:
            by_slug.setdefault(m["slug"], []).append((int(m["n"]), f))
    products = Product.objects.in_bulk(by_slug.keys(), field_name="slug")
    count = 0
    for slug, files in by_slug.items():
        product = products.get(slug)
        if product is None:
            continue
        with transaction.atomic():
            existing = product.images.filter(is_render=True)
            if existing.exists() and not replace:
                continue
            for img in existing:
                img.image.delete(save=False)
                img.delete()
            for n, f in sorted(files):
                with f.open("rb") as fh:
                    pi = ProductImage(product=product, alt=product.name, sort_order=100 + n, is_render=True)
                    pi.image.save(f"renders/{slug}-{n}.webp", File(fh), save=True)
                count += 1
    if stdout:
        stdout.write(f"Imported {count} renders for {len(by_slug)} products.")
    return count


class Command(BaseCommand):
    help = "Import generated product renders into ProductImage."

    def add_arguments(self, parser):
        parser.add_argument("directory")
        parser.add_argument("--keep", action="store_true", help="Do not replace existing renders")

    def handle(self, *args, **opts):
        import_renders(opts["directory"], self.stdout, replace=not opts["keep"])
