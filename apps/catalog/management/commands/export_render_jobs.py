"""Print a JSON list of products for tools/render_products.mjs."""
import json

from django.core.management.base import BaseCommand

from apps.catalog.models import Product


class Command(BaseCommand):
    help = "Export products as render jobs (JSON) for the 3D photo studio."

    def handle(self, *args, **opts):
        jobs = [
            {"slug": p.slug, "name": p.name, "brand": p.brand.name, "kind": p.category.kind,
             "compat": p.compat, "color": p.accent_color}
            for p in Product.objects.select_related("brand", "category").order_by("pk")
        ]
        self.stdout.write(json.dumps(jobs, ensure_ascii=False))
