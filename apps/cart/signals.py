from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from .models import Cart
from .services import merge_carts


@receiver(user_logged_in)
def merge_on_login(sender, request, user, **kwargs):
    # Django rotates the session key on login but keeps session data, so the
    # anonymous cart key is remembered in the session itself.
    old_key = request.session.pop("cart_session_key", None) if request is not None else None
    if not old_key:
        return
    session_cart = Cart.objects.filter(session_key=old_key, user__isnull=True).first()
    merge_carts(session_cart, user)
