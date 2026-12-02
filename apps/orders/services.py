"""Checkout and order status workflow."""
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from django.utils.translation import get_language
from django.utils.translation import gettext as _

from apps.builder.models import PCBuild
from apps.catalog.models import Product
from apps.core import roles
from apps.notifications.models import Notification
from apps.notifications.services import notify

from .models import Delivery, Order, OrderItem, OrderStatus, OrderStatusHistory, PaymentMethod, PaymentStatus

S = OrderStatus


class CheckoutError(Exception):
    pass


class TransitionError(Exception):
    pass


# Allowed manual transitions (dashboard). Payment-related statuses
# (awaiting_payment → payment_review → payment_confirmed) are driven by
# receipt upload and payment review, not by manual changes.
TRANSITIONS = {
    S.NEW: {S.CONFIRMED, S.CANCELLED},
    S.AWAITING_PAYMENT: {S.CANCELLED},
    S.PAYMENT_REVIEW: {S.CANCELLED},
    S.PAYMENT_CONFIRMED: {S.CONFIRMED, S.CANCELLED},
    S.CONFIRMED: {S.ASSEMBLING, S.HANDED_TO_COURIER, S.CANCELLED},
    S.ASSEMBLING: {S.HANDED_TO_COURIER, S.CANCELLED},
    S.HANDED_TO_COURIER: {S.IN_DELIVERY, S.ASSEMBLING},
    S.IN_DELIVERY: {S.DELIVERED, S.HANDED_TO_COURIER},
    S.DELIVERED: {S.COMPLETED},
    S.COMPLETED: set(),
    S.CANCELLED: set(),
}
COURIER_TRANSITIONS = {(S.HANDED_TO_COURIER, S.IN_DELIVERY), (S.IN_DELIVERY, S.DELIVERED),
                       (S.IN_DELIVERY, S.HANDED_TO_COURIER)}


def delivery_cost_for(city, subtotal: Decimal) -> Decimal:
    if subtotal >= Decimal(settings.FREE_DELIVERY_THRESHOLD) and city.region == "dushanbe":
        return Decimal("0")
    return city.delivery_cost


def record_history(order, user=None, comment=""):
    return OrderStatusHistory.objects.create(
        order=order, status=order.status, payment_status=order.payment_status, comment=comment[:500], changed_by=user
    )


@transaction.atomic
def place_order(*, cart, user, data: dict) -> Order:
    """Create an order from the cart.

    ``data`` holds cleaned checkout form values. Prices are copied into
    order items (snapshot), stock is reserved, the cart is emptied.
    """
    lines = list(cart.lines())
    if not lines:
        raise CheckoutError(_("Your cart is empty."))

    # Collect required quantities per product and lock rows (deterministic order avoids deadlocks)
    need: dict[int, int] = {}
    for line in lines:
        if line.is_build:
            for bi in line.build.items.all():
                need[bi.product_id] = need.get(bi.product_id, 0) + bi.quantity * line.quantity
        else:
            need[line.product_id] = need.get(line.product_id, 0) + line.quantity
    locked = {p.pk: p for p in Product.objects.select_for_update().filter(pk__in=need).order_by("pk")}
    shortages = [locked[pid].name if pid in locked else str(pid)
                 for pid, qty in need.items() if pid not in locked or locked[pid].stock < qty
                 or not locked[pid].is_active]
    if shortages:
        raise CheckoutError(_("Not enough stock for: %(items)s") % {"items": ", ".join(shortages)})

    method = data["payment_method"]
    city = data["city"]
    order = Order(
        user=user,
        payment_method=method,
        status=S.AWAITING_PAYMENT if method == PaymentMethod.BANK_TRANSFER else S.NEW,
        payment_status=PaymentStatus.UNPAID,
        first_name=data["first_name"], last_name=data["last_name"], phone=data["phone"],
        email=data.get("email") or (user.email if user else ""),
        city=city, district=data.get("district", ""), address=data["address"],
        apartment=data.get("apartment", ""), landmark=data.get("landmark", ""), comment=data.get("comment", ""),
        subtotal=Decimal("0"), total=Decimal("0"), language=(get_language() or "tg")[:2],
    )
    order.save()

    subtotal = Decimal("0")
    items = []
    for line in lines:
        if line.is_build:
            build = line.build
            for bi in build.items.all():
                p = locked[bi.product_id]
                bi.price_snapshot = p.price  # freeze the build's prices at checkout
                bi.save(update_fields=["price_snapshot"])
                qty = bi.quantity * line.quantity
                items.append(OrderItem(order=order, product=p, product_name=p.name, sku=p.sku, unit_price=p.price,
                                       quantity=qty, build=build, build_name=build.name, slot=bi.slot))
                subtotal += p.price * qty
            build.status = PCBuild.Status.ORDERED
            build.user = build.user or user
            build.save(update_fields=["status", "user"])
        else:
            p = locked[line.product_id]
            items.append(OrderItem(order=order, product=p, product_name=p.name, sku=p.sku, unit_price=p.price,
                                   quantity=line.quantity))
            subtotal += p.price * line.quantity
    OrderItem.objects.bulk_create(items)

    for pid, qty in need.items():
        Product.objects.filter(pk=pid).update(stock=F("stock") - qty, sales_count=F("sales_count") + qty)

    order.subtotal = subtotal
    order.delivery_cost = delivery_cost_for(city, subtotal)
    order.total = subtotal + order.delivery_cost
    order.save(update_fields=["subtotal", "delivery_cost", "total"])

    from apps.payments.models import Payment

    Payment.objects.create(order=order, method=method, amount=order.total)
    Delivery.objects.create(order=order)
    record_history(order, user, _("Order placed"))
    cart.items.all().delete()

    if user is not None:
        transaction.on_commit(lambda: notify(user, Notification.Kind.ORDER_CREATED, order=order,
                                             link=order.get_absolute_url(), sms=True))
    return order


def allowed_transitions(order, user) -> list[str]:
    """Statuses the given staff user may move the order to."""
    targets = []
    for target in TRANSITIONS.get(order.status, set()):
        if _can_transition(order, target, user):
            targets.append(target)
    order_index = list(S.values)
    return sorted(targets, key=order_index.index)


def _can_transition(order, target, user) -> bool:
    if target not in TRANSITIONS.get(order.status, set()):
        return False
    is_manager = roles.has_role(user, roles.MANAGER)
    if not is_manager:
        if not roles.has_role(user, roles.COURIER):
            return False
        if (order.status, target) not in COURIER_TRANSITIONS:
            return False
        delivery = getattr(order, "delivery", None)
        if delivery is None or delivery.courier_id != user.pk:
            return False
    # Bank-transfer orders must be paid before confirmation
    if target == S.CONFIRMED and order.is_bank_transfer and not order.is_paid:
        return False
    # Completion requires money received (cash marked as collected)
    if target == S.COMPLETED and order.payment_status != PaymentStatus.CONFIRMED:
        return False
    if target == S.CANCELLED and not is_manager:
        return False
    return True


@transaction.atomic
def change_status(order, target, user, comment=""):
    order = Order.objects.select_for_update().get(pk=order.pk)
    if not _can_transition(order, target, user):
        raise TransitionError(_("This status change is not allowed."))
    order.status = target
    delivery, _created = Delivery.objects.get_or_create(order=order)
    if target == S.HANDED_TO_COURIER:
        delivery.status = Delivery.Status.ASSIGNED if delivery.courier_id else Delivery.Status.PENDING
    elif target == S.IN_DELIVERY:
        delivery.status = Delivery.Status.IN_TRANSIT
    elif target == S.DELIVERED:
        delivery.status = Delivery.Status.DELIVERED
        delivery.delivered_at = timezone.now()
    delivery.save()

    if target == S.CANCELLED:
        _restore_stock(order)
        if order.payment_status == PaymentStatus.CONFIRMED:
            order.payment_status = PaymentStatus.REFUNDED
            comment = (comment + " " + _("Refund required.")).strip()
    order.save(update_fields=["status", "payment_status", "updated_at"])
    if hasattr(order, "payment"):
        order.payment.status = order.payment_status
        order.payment.save(update_fields=["status", "updated_at"])
    record_history(order, user, comment)

    kind = {
        S.HANDED_TO_COURIER: Notification.Kind.ORDER_SHIPPED,
        S.DELIVERED: Notification.Kind.ORDER_DELIVERED,
    }.get(target, Notification.Kind.ORDER_STATUS)
    if order.user_id:
        transaction.on_commit(lambda: notify(order.user, kind, order=order, link=order.get_absolute_url(),
                                             sms=target in (S.CONFIRMED, S.HANDED_TO_COURIER, S.DELIVERED)))
    return order


def _restore_stock(order):
    if order.stock_restored:
        return
    for item in order.items.all():
        if item.product_id:
            Product.objects.filter(pk=item.product_id).update(
                stock=F("stock") + item.quantity, sales_count=F("sales_count") - item.quantity
            )
    order.stock_restored = True
    order.save(update_fields=["stock_restored"])


@transaction.atomic
def cancel_by_customer(order, user):
    order = Order.objects.select_for_update().get(pk=order.pk)
    if order.user_id != user.pk or not order.can_cancel:
        raise TransitionError(_("This order can no longer be cancelled."))
    order.status = S.CANCELLED
    _restore_stock(order)
    order.save(update_fields=["status", "updated_at"])
    record_history(order, user, _("Cancelled by customer"))
    return order


@transaction.atomic
def mark_cash_received(order, user, comment=""):
    """Cash on delivery: courier/manager confirms that money was received."""
    order = Order.objects.select_for_update().get(pk=order.pk)
    if order.payment_method != PaymentMethod.CASH_ON_DELIVERY or order.payment_status == PaymentStatus.CONFIRMED:
        raise TransitionError(_("Payment cannot be marked as received for this order."))
    if order.status not in (S.IN_DELIVERY, S.DELIVERED, S.HANDED_TO_COURIER):
        raise TransitionError(_("Cash can be marked as received only during or after delivery."))
    delivery = order.delivery
    if not roles.has_role(user, roles.MANAGER):
        if not (roles.has_role(user, roles.COURIER) and delivery.courier_id == user.pk):
            raise TransitionError(_("You are not allowed to do this."))
    order.payment_status = PaymentStatus.CONFIRMED
    order.save(update_fields=["payment_status", "updated_at"])
    delivery.cash_collected = True
    delivery.save(update_fields=["cash_collected", "updated_at"])
    payment = order.payment
    payment.status = PaymentStatus.CONFIRMED
    payment.reviewed_by = user
    payment.reviewed_at = timezone.now()
    payment.save()
    record_history(order, user, comment or _("Cash received from the customer"))
    if order.user_id:
        transaction.on_commit(lambda: notify(order.user, Notification.Kind.PAYMENT_CONFIRMED, order=order,
                                             link=order.get_absolute_url()))
    return order
