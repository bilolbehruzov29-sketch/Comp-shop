from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _

from apps.core import roles
from apps.orders.models import Order
from apps.orders.services import TransitionError

from . import services
from .forms import ReceiptUploadForm
from .models import BankAccount, PaymentReceipt


@login_required
def pay(request, number):
    order = get_object_or_404(Order.objects.select_related("payment"), number=number, user=request.user)
    if not order.is_bank_transfer:
        return redirect("orders:detail", number=number)
    form = ReceiptUploadForm()
    if request.method == "POST":
        form = ReceiptUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                services.submit_receipt(order, request.user, form.cleaned_data["file"], form.cleaned_data["note"])
            except TransitionError as exc:
                messages.error(request, str(exc))
            else:
                messages.success(request, _(
                    "The receipt has been sent. Payment status: awaiting verification. "
                    "We will notify you after the manager checks the transfer."))
                return redirect("payments:pay", number=number)
    return render(request, "payments/pay.html", {
        "order": order,
        "accounts": BankAccount.objects.filter(is_active=True),
        "form": form,
        "receipts": order.payment.receipts.all(),
        "max_mb": settings.RECEIPT_MAX_UPLOAD_MB,
    })


@login_required
def receipt_file(request, pk):
    """Serve a receipt only to its owner or to managers."""
    receipt = get_object_or_404(PaymentReceipt.objects.select_related("payment__order"), pk=pk)
    order = receipt.payment.order
    if order.user_id != request.user.pk and not roles.has_role(request.user, roles.MANAGER):
        raise Http404
    try:
        fh = receipt.file.open("rb")
    except FileNotFoundError:
        raise Http404
    response = FileResponse(fh, content_type="application/pdf" if receipt.is_pdf else None)
    response["Content-Disposition"] = "inline"
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store"
    return response
