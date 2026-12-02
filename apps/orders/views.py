from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.accounts.models import Address
from apps.cart.services import get_cart
from apps.core import roles
from apps.core.models import City

from . import services
from .forms import CheckoutForm
from .models import Order, OrderStatus, PaymentMethod


@login_required
def checkout(request):
    cart = get_cart(request, create=False)
    lines = list(cart.lines()) if cart else []
    if not lines:
        messages.info(request, _("Your cart is empty."))
        return redirect("cart:detail")
    subtotal = sum((line.line_total for line in lines), 0)
    user = request.user
    addresses = list(user.addresses.select_related("city"))
    default = next((a for a in addresses if a.is_default), None)
    initial = {"first_name": user.first_name, "last_name": user.last_name, "phone": user.phone}
    if default:
        initial.update(city=default.city_id, district=default.district, address=default.street,
                       apartment=default.apartment, landmark=default.landmark, phone=default.phone or user.phone,
                       save_address=False)
    form = CheckoutForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        if any(not line.available for line in lines):
            messages.error(request, _("Some items are not available in the requested quantity."))
            return redirect("cart:detail")
        data = form.cleaned_data
        try:
            order = services.place_order(cart=cart, user=user, data=data)
        except services.CheckoutError as exc:
            messages.error(request, str(exc))
            return redirect("cart:detail")
        if data.get("save_address"):
            exists = user.addresses.filter(city=data["city"], street=data["address"],
                                           apartment=data.get("apartment", "")).exists()
            if not exists:
                Address.objects.create(user=user, recipient=f"{data['first_name']} {data['last_name']}",
                                       phone=data["phone"], city=data["city"], district=data.get("district", ""),
                                       street=data["address"], apartment=data.get("apartment", ""),
                                       landmark=data.get("landmark", ""))
        if not user.phone:
            user.phone = data["phone"]
            user.save(update_fields=["phone"])
        messages.success(request, _("Order %(num)s has been placed!") % {"num": order.number})
        if order.payment_method == PaymentMethod.BANK_TRANSFER:
            return redirect("payments:pay", number=order.number)
        return redirect("orders:detail", number=order.number)
    cities_json = {str(c.pk): {"cost": float(c.delivery_cost), "region": c.region, "days": c.delivery_days}
                   for c in City.objects.filter(is_active=True)}
    return render(request, "orders/checkout.html", {
        "form": form, "lines": lines, "subtotal": subtotal, "addresses": addresses, "cities_json": cities_json,
        "free_threshold": settings.FREE_DELIVERY_THRESHOLD,
    })


def _get_order_for(request, number):
    order = get_object_or_404(Order.objects.select_related("city", "payment", "delivery__courier"), number=number)
    if order.user_id == request.user.pk:
        return order
    if roles.is_staff_member(request.user):
        return order
    raise Http404


@login_required
def order_detail(request, number):
    order = _get_order_for(request, number)
    singles, builds = order.grouped_items()
    flow = _progress(order)
    return render(request, "orders/detail.html", {
        "order": order, "singles": singles, "builds": builds, "flow": flow,
        "history": order.history.select_related("changed_by"),
        "receipts": order.payment.receipts.all() if hasattr(order, "payment") else [],
        "section": "orders",
    })


def _progress(order):
    """Steps for the visual tracker."""
    S = OrderStatus
    if order.payment_method == PaymentMethod.BANK_TRANSFER:
        steps = [S.AWAITING_PAYMENT, S.PAYMENT_REVIEW, S.PAYMENT_CONFIRMED, S.CONFIRMED, S.ASSEMBLING,
                 S.HANDED_TO_COURIER, S.IN_DELIVERY, S.DELIVERED, S.COMPLETED]
    else:
        steps = [S.NEW, S.CONFIRMED, S.ASSEMBLING, S.HANDED_TO_COURIER, S.IN_DELIVERY, S.DELIVERED, S.COMPLETED]
    reached = set(order.history.values_list("status", flat=True)) | {order.status}
    current = steps.index(order.status) if order.status in steps else -1
    return [{"key": s, "label": S(s).label, "done": (i < current) or (s in reached and i <= current),
             "current": i == current} for i, s in enumerate(steps)]


@login_required
def my_orders(request, history=False):
    qs = request.user.orders.select_related("city").prefetch_related("items")
    finished = [OrderStatus.COMPLETED, OrderStatus.CANCELLED, OrderStatus.DELIVERED]
    qs = qs.filter(status__in=finished) if history else qs.exclude(status__in=finished)
    page = Paginator(qs, 10).get_page(request.GET.get("page"))
    return render(request, "cabinet/orders.html", {
        "page_obj": page, "orders": page.object_list, "history": history,
        "section": "history" if history else "orders"})


@login_required
@require_POST
def cancel_order(request, number):
    order = get_object_or_404(Order, number=number, user=request.user)
    try:
        services.cancel_by_customer(order, request.user)
        messages.info(request, _("The order has been cancelled."))
    except services.TransitionError as exc:
        messages.error(request, str(exc))
    return redirect("orders:detail", number=number)
