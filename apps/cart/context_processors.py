from .models import Cart


def cart(request):
    count = 0
    if request.user.is_authenticated:
        c = Cart.objects.filter(user=request.user).first()
    else:
        key = request.session.get("cart_session_key") or request.session.session_key
        c = Cart.objects.filter(session_key=key, user__isnull=True).first() if key else None
    if c is not None:
        count = c.count
    return {"cart_count": count}
