from django.db.models import Count, Q
from django.shortcuts import render

from apps.catalog.models import Category, CategoryGroup, Product


def _fav_ids(request):
    if request.user.is_authenticated:
        return set(request.user.favorites.values_list("product_id", flat=True))
    return set()


def home(request):
    base = Product.objects.active().with_relations()
    popular = base.filter(is_featured=True).order_by("-sales_count")[:8]
    if not popular:
        popular = base.order_by("-sales_count")[:8]
    categories = (Category.objects.filter(is_active=True)
                  .annotate(n=Count("products", filter=Q(products__is_active=True))).filter(n__gt=0))
    return render(request, "core/home.html", {
        "popular": popular,
        "new_arrivals": base.filter(is_new=True).order_by("-created_at")[:8],
        "specials": base.filter(old_price__isnull=False).order_by("-sales_count")[:4],
        "laptops": base.filter(category__kind__in=["laptop", "gaming_laptop"]).order_by("-sales_count")[:4],
        "ready_pcs": base.filter(category__kind__in=["gaming_pc", "office_pc", "workstation"]).order_by(
            "-sales_count")[:4],
        "component_categories": [c for c in categories if c.group == CategoryGroup.COMPONENTS],
        "ready_categories": [c for c in categories if c.group == CategoryGroup.READY],
        "favorite_ids": _fav_ids(request),
        "products_count": Product.objects.active().count(),
    })


def contacts(request):
    return render(request, "core/contacts.html")


def delivery_info(request):
    from apps.core.models import City

    return render(request, "core/delivery.html", {"cities": City.objects.filter(is_active=True)})


def error_404(request, exception):
    return render(request, "errors/404.html", status=404)


def error_403(request, exception):
    return render(request, "errors/403.html", status=403)


def error_500(request):
    return render(request, "errors/500.html", status=500)
