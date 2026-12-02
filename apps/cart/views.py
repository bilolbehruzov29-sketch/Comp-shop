from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.catalog.models import Product

from .models import MAX_QTY_PER_LINE, CartItem
from .services import add_product, get_cart


def _is_fetch(request):
    return request.headers.get("x-requested-with") == "fetch"


def cart_detail(request):
    cart = get_cart(request, create=False)
    lines = list(cart.lines()) if cart else []
    total = sum((line.line_total for line in lines), 0)
    has_problems = any(not line.available for line in lines)
    return render(request, "cart/cart.html", {"lines": lines, "total": total, "has_problems": has_problems})


@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    try:
        qty = max(1, min(int(request.POST.get("quantity", 1)), MAX_QTY_PER_LINE))
    except ValueError:
        qty = 1
    if product.stock <= 0:
        msg, ok = _("Sorry, %(name)s is out of stock.") % {"name": product.name}, False
    else:
        cart = get_cart(request)
        add_product(cart, product, qty)
        msg, ok = _("%(name)s added to cart.") % {"name": product.name}, True
    if _is_fetch(request):
        cart = get_cart(request, create=False)
        return JsonResponse({"ok": ok, "message": msg, "count": cart.count if cart else 0}, status=200 if ok else 409)
    (messages.success if ok else messages.error)(request, msg)
    return redirect(request.POST.get("next") or "cart:detail")


@require_POST
def cart_update(request, item_id):
    cart = get_cart(request, create=False)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    try:
        qty = int(request.POST.get("quantity", item.quantity))
    except ValueError:
        qty = item.quantity
    if qty <= 0:
        item.delete()
    else:
        item.quantity = min(qty, item.max_quantity)
        item.save(update_fields=["quantity", "updated_at"])
    if _is_fetch(request):
        lines = list(cart.lines())
        total = sum((line.line_total for line in lines), 0)
        html = render_to_string("cart/_summary.html", {"lines": lines, "total": total,
                                                         "has_problems": any(not ln.available for ln in lines)},
                                request=request)
        line = next((ln for ln in lines if ln.pk == item.pk), None)
        return JsonResponse({
            "count": cart.count, "summary": html,
            "line_total": render_to_string("cart/_money.html", {"value": line.line_total}) if line else "",
            "quantity": line.quantity if line else 0,
        })
    return redirect("cart:detail")


@require_POST
def cart_remove(request, item_id):
    cart = get_cart(request, create=False)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    if item.is_build and item.build.status == "in_cart":
        build = item.build
        item.delete()
        if build.user_id is None:
            build.delete()
        else:
            build.status = "saved"
            build.save(update_fields=["status"])
    else:
        item.delete()
    messages.info(request, _("Item removed from cart."))
    return redirect("cart:detail")
