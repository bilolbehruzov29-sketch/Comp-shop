from django.db import transaction

from .models import MAX_QTY_PER_LINE, Cart, CartItem


def _ensure_session(request):
    if not request.session.session_key:
        request.session.save()
    return request.session.session_key


def get_cart(request, create=True):
    """Return the current cart (user's or session's)."""
    cached = getattr(request, "_cart", None)
    if cached is not None:
        return cached
    cart = None
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart is None and create:
            cart = Cart.objects.create(user=request.user)
    else:
        key = request.session.get("cart_session_key") or request.session.session_key
        if key:
            cart = Cart.objects.filter(session_key=key, user__isnull=True).first()
        if cart is None and create:
            cart = Cart.objects.create(session_key=_ensure_session(request))
            request.session["cart_session_key"] = cart.session_key
    request._cart = cart
    return cart


def add_product(cart, product, quantity=1):
    quantity = max(1, int(quantity))
    with transaction.atomic():
        item, created = CartItem.objects.select_for_update().get_or_create(
            cart=cart, product=product, defaults={"quantity": 0}
        )
        item.quantity = min(item.quantity + quantity, MAX_QTY_PER_LINE, max(product.stock, 1))
        item.save()
    return item


def add_build(cart, build):
    return CartItem.objects.create(cart=cart, build=build, quantity=1)


def merge_carts(session_cart, user):
    """Move items of an anonymous cart into the user's cart after login."""
    if session_cart is None:
        return
    user_cart, _ = Cart.objects.get_or_create(user=user)
    if user_cart.pk == session_cart.pk:
        return
    with transaction.atomic():
        for item in session_cart.items.all():
            if item.product_id:
                add_product(user_cart, item.product, item.quantity)
            else:
                item.cart = user_cart
                item.save(update_fields=["cart"])
                if item.build.user_id is None:
                    item.build.user = user
                    item.build.save(update_fields=["user"])
        session_cart.delete()
