from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Max, Min, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.builder.models import SLOT_ORDER
from apps.orders.models import OrderStatus

from .filters import SORT_LABELS, apply_filters, facet_values
from .forms import ReviewForm
from .models import Brand, Category, CategoryGroup, Favorite, Product, Review

PAGE_SIZE = 12


def _favorite_ids(request):
    if request.user.is_authenticated:
        return set(request.user.favorites.values_list("product_id", flat=True))
    return set()


def _listing(request, base_qs, category=None, title="", extra=None):
    kind = category.kind if category else None
    qs, state = apply_filters(base_qs, request.GET, kind)
    page = Paginator(qs.with_relations(), PAGE_SIZE).get_page(request.GET.get("page"))
    brands = Brand.objects.filter(products__in=base_qs).annotate(n=Count("products", filter=Q(products__in=base_qs))
                                                                ).distinct().order_by("name")
    bounds = base_qs.aggregate(lo=Min("price"), hi=Max("price"))
    ctx = {
        "category": category,
        "title": title,
        "page_obj": page,
        "products": page.object_list,
        "state": state,
        "brands": brands,
        "facets": facet_values(base_qs, kind) if kind else [],
        "sort_labels": SORT_LABELS,
        "price_bounds": bounds,
        "favorite_ids": _favorite_ids(request),
        "categories_components": Category.objects.filter(is_active=True, group=CategoryGroup.COMPONENTS),
        "categories_ready": Category.objects.filter(is_active=True, group=CategoryGroup.READY),
        "total_found": page.paginator.count,
    }
    if extra:
        ctx.update(extra)
    template = "catalog/_results.html" if request.headers.get("x-requested-with") == "fetch" else "catalog/list.html"
    return render(request, template, ctx)


def catalog_index(request):
    qs = Product.objects.active()
    group = request.GET.get("group")
    if group in CategoryGroup.values:
        qs = qs.filter(category__group=group)
    title = _("Catalog")
    if request.GET.get("q"):
        title = _("Search results")
    return _listing(request, qs, title=title, extra={"group": group})


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    qs = Product.objects.active().filter(category=category)
    return _listing(request, qs, category=category, title=category.name)


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.active().with_relations().prefetch_related("specs"), slug=slug)
    reviews = product.reviews.filter(is_approved=True).select_related("user")[:20]
    related = (Product.objects.active().with_relations().filter(category=product.category)
               .exclude(pk=product.pk).order_by("-sales_count")[:4])
    user_review = None
    if request.user.is_authenticated:
        user_review = product.reviews.filter(user=request.user).first()
    return render(request, "catalog/product.html", {
        "product": product,
        "specs": product.specs.all(),
        "reviews": reviews,
        "related": related,
        "review_form": ReviewForm(instance=user_review),
        "user_review": user_review,
        "is_favorite": product.pk in _favorite_ids(request),
        "builder_slot": product.category.kind if product.category.kind in SLOT_ORDER else None,
    })


@require_POST
def toggle_favorite(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "login_required", "message": _("Sign in to add products to favorites.")},
                            status=401)
    product = get_object_or_404(Product, pk=pk, is_active=True)
    fav, created = Favorite.objects.get_or_create(user=request.user, product=product)
    if not created:
        fav.delete()
    is_fav = created
    msg = _("Added to favorites") if is_fav else _("Removed from favorites")
    if request.headers.get("x-requested-with") == "fetch":
        return JsonResponse({"favorite": is_fav, "message": msg, "count": request.user.favorites.count()})
    messages.success(request, msg)
    return redirect(request.POST.get("next") or product.get_absolute_url())


@login_required
def favorites(request):
    favs = request.user.favorites.select_related("product__category", "product__brand").prefetch_related(
        "product__images")
    return render(request, "cabinet/favorites.html", {
        "products": [f.product for f in favs], "favorite_ids": _favorite_ids(request), "section": "favorites"})


@login_required
@require_POST
def submit_review(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    instance = Review.objects.filter(product=product, user=request.user).first()
    form = ReviewForm(request.POST, instance=instance)
    if form.is_valid():
        review = form.save(commit=False)
        review.product = product
        review.user = request.user
        review.is_verified_purchase = request.user.orders.filter(
            items__product=product, status__in=[OrderStatus.DELIVERED, OrderStatus.COMPLETED]).exists()
        review.save()
        product.recalc_rating()
        messages.success(request, _("Thank you for your review!"))
    else:
        messages.error(request, _("Please check the review form."))
    return redirect(product.get_absolute_url() + "#reviews")
