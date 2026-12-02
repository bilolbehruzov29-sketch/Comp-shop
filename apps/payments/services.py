"""Bank-transfer payment workflow.

Uploading a receipt NEVER marks an order as paid: it only moves the
payment to "awaiting verification". Only staff (manager/admin) can
confirm or reject the payment after checking the bank statement.
"""
import mimetypes

from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.core import roles
from apps.notifications.models import Notification
from apps.notifications.services import notify
from apps.orders.models import Order, OrderStatus, PaymentMethod, PaymentStatus
from apps.orders.services import TransitionError, record_history

from .models import PaymentReceipt


@transaction.atomic
def submit_receipt(order, user, upload, note=""):
    order = Order.objects.select_for_update().get(pk=order.pk)
    if order.user_id != user.pk:
        raise TransitionError(_("You are not allowed to do this."))
    if not order.can_upload_receipt:
        raise TransitionError(_("A receipt cannot be uploaded for this order now."))
    payment = order.payment
    receipt = PaymentReceipt(payment=payment, uploaded_by=user, note=note[:300],
                             original_name=upload.name[:200],
                             content_type=mimetypes.guess_type(upload.name)[0] or "")
    receipt.file = upload
    receipt.full_clean(exclude=["payment"])
    receipt.save()
    payment.status = PaymentStatus.PENDING_REVIEW
    payment.save(update_fields=["status", "updated_at"])
    order.payment_status = PaymentStatus.PENDING_REVIEW
    order.status = OrderStatus.PAYMENT_REVIEW
    order.save(update_fields=["status", "payment_status", "updated_at"])
    record_history(order, user, _("Payment receipt uploaded"))
    return receipt


def _check_reviewer(user):
    if not roles.has_role(user, roles.MANAGER):
        raise TransitionError(_("You are not allowed to do this."))


@transaction.atomic
def confirm_payment(order, user, comment=""):
    _check_reviewer(user)
    order = Order.objects.select_for_update().get(pk=order.pk)
    if order.payment_method != PaymentMethod.BANK_TRANSFER:
        raise TransitionError(_("Only bank transfers are verified here."))
    if order.payment_status not in (PaymentStatus.PENDING_REVIEW, PaymentStatus.UNPAID, PaymentStatus.REJECTED):
        raise TransitionError(_("The payment cannot be confirmed in its current state."))
    if order.status == OrderStatus.CANCELLED:
        raise TransitionError(_("The order is cancelled."))
    now = timezone.now()
    payment = order.payment
    payment.receipts.filter(status=PaymentReceipt.Status.PENDING).update(
        status=PaymentReceipt.Status.ACCEPTED, reviewed_by=user, reviewed_at=now, review_comment=comment[:500]
    )
    payment.status = PaymentStatus.CONFIRMED
    payment.reviewed_by, payment.reviewed_at, payment.admin_comment = user, now, comment[:500]
    payment.save()
    order.payment_status = PaymentStatus.CONFIRMED
    if order.status in (OrderStatus.AWAITING_PAYMENT, OrderStatus.PAYMENT_REVIEW, OrderStatus.NEW):
        order.status = OrderStatus.PAYMENT_CONFIRMED
    order.save(update_fields=["status", "payment_status", "updated_at"])
    record_history(order, user, comment or _("Payment verified"))
    if order.user_id:
        transaction.on_commit(lambda: notify(order.user, Notification.Kind.PAYMENT_CONFIRMED, order=order,
                                             link=order.get_absolute_url(), sms=True))
    return order


@transaction.atomic
def reject_payment(order, user, comment):
    _check_reviewer(user)
    if not comment.strip():
        raise TransitionError(_("Please specify the reason for rejection."))
    order = Order.objects.select_for_update().get(pk=order.pk)
    if order.payment_status != PaymentStatus.PENDING_REVIEW:
        raise TransitionError(_("There is no payment awaiting verification."))
    now = timezone.now()
    payment = order.payment
    payment.receipts.filter(status=PaymentReceipt.Status.PENDING).update(
        status=PaymentReceipt.Status.REJECTED, reviewed_by=user, reviewed_at=now, review_comment=comment[:500]
    )
    payment.status = PaymentStatus.REJECTED
    payment.reviewed_by, payment.reviewed_at, payment.admin_comment = user, now, comment[:500]
    payment.save()
    order.payment_status = PaymentStatus.REJECTED
    order.status = OrderStatus.AWAITING_PAYMENT
    order.save(update_fields=["status", "payment_status", "updated_at"])
    record_history(order, user, comment)
    if order.user_id:
        transaction.on_commit(lambda: notify(order.user, Notification.Kind.PAYMENT_REJECTED, order=order,
                                             comment=comment, link=order.get_absolute_url(), sms=True))
    return order
