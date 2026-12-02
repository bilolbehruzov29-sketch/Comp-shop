from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import translation
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.notifications.models import Notification
from apps.notifications.services import notify
from apps.notifications.sms import get_sms_backend

from . import phone as phone_service
from .forms import AddressForm, PhoneCodeForm, PhoneRequestForm, ProfileExtraForm, ProfileForm, SettingsForm
from .models import Address, PhoneVerification, UserProfile


def _client_ip(request):
    return request.META.get("REMOTE_ADDR")


def _profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


@login_required
def profile(request):
    prof = _profile(request.user)
    form = ProfileForm(request.POST or None, instance=request.user)
    extra = ProfileExtraForm(request.POST or None, instance=prof)
    if request.method == "POST" and form.is_valid() and extra.is_valid():
        form.save()
        extra.save()
        messages.success(request, _("Your data has been saved."))
        return redirect("accounts:profile")
    orders = request.user.orders.all()
    stats = {
        "orders": orders.count(),
        "active": orders.exclude(status__in=["completed", "cancelled"]).count(),
        "builds": request.user.pc_builds.exclude(status="in_cart").count(),
        "favorites": request.user.favorites.count(),
    }
    return render(request, "cabinet/profile.html", {
        "form": form, "extra": extra, "stats": stats, "recent_orders": orders[:3], "section": "profile",
    })


@login_required
def phone_verify(request):
    backend = get_sms_backend()
    user = request.user
    request_form = PhoneRequestForm(initial={"phone": user.phone})
    code_form = PhoneCodeForm()
    active = PhoneVerification.objects.filter(user=user, is_used=False).first()
    if active and active.is_expired:
        active = None
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "send":
            request_form = PhoneRequestForm(request.POST)
            if request_form.is_valid():
                try:
                    result = phone_service.send_code(user, request_form.cleaned_data["phone"], _client_ip(request))
                except phone_service.VerificationError as exc:
                    messages.error(request, str(exc))
                else:
                    if result.simulated:
                        messages.warning(request, _(
                            "Development mode: SMS provider is not connected, no SMS was sent. "
                            "The code was written to the server log."))
                    else:
                        messages.success(request, _("We have sent a 6-digit code to %(phone)s.")
                                         % {"phone": result.verification.phone})
                    return redirect("accounts:phone")
        elif action == "verify":
            code_form = PhoneCodeForm(request.POST)
            if code_form.is_valid():
                try:
                    phone_service.verify_code(user, code_form.cleaned_data["code"])
                except phone_service.VerificationError as exc:
                    messages.error(request, str(exc))
                    return redirect("accounts:phone")
                notify(user, Notification.Kind.PHONE, link="")
                messages.success(request, _("Phone number confirmed."))
                return redirect("accounts:profile")
    return render(request, "cabinet/phone.html", {
        "request_form": request_form, "code_form": code_form, "active": active,
        "sms_available": backend.is_configured, "sms_simulated": backend.simulated,
        "resend_in": phone_service.seconds_until_resend(user), "section": "profile",
    })


@login_required
def addresses(request):
    return render(request, "cabinet/addresses.html", {
        "addresses": request.user.addresses.select_related("city"), "section": "addresses"})


@login_required
def address_edit(request, pk=None):
    instance = get_object_or_404(Address, pk=pk, user=request.user) if pk else None
    form = AddressForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        address = form.save(commit=False)
        address.user = request.user
        address.save()
        messages.success(request, _("Address saved."))
        nxt = request.GET.get("next")
        if nxt == "checkout":
            return redirect("orders:checkout")
        return redirect("accounts:addresses")
    if instance is None and not request.POST:
        form.initial.update({"recipient": request.user.get_full_name(), "phone": request.user.phone})
    return render(request, "cabinet/address_form.html", {"form": form, "instance": instance, "section": "addresses"})


@login_required
@require_POST
def address_delete(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    was_default = address.is_default
    address.delete()
    if was_default:
        first = request.user.addresses.first()
        if first:
            first.is_default = True
            first.save()
    messages.success(request, _("Address deleted."))
    return redirect("accounts:addresses")


@login_required
@require_POST
def address_default(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    address.is_default = True
    address.save()
    return redirect("accounts:addresses")


@login_required
def settings_view(request):
    prof = _profile(request.user)
    form = SettingsForm(request.POST or None, instance=prof)
    if request.method == "POST" and form.is_valid():
        prof = form.save()
        translation.activate(prof.language)
        messages.success(request, _("Settings saved."))
        from django.urls import reverse

        response = HttpResponseRedirect(reverse("accounts:settings"))
        response.set_cookie("theme", prof.theme, max_age=365 * 24 * 3600, samesite="Lax")
        response.set_cookie("accent", prof.accent, max_age=365 * 24 * 3600, samesite="Lax")
        from django.conf import settings as dj_settings

        response.set_cookie(dj_settings.LANGUAGE_COOKIE_NAME, prof.language, max_age=365 * 24 * 3600, samesite="Lax")
        return response
    from .models import ACCENT_SWATCHES

    return render(request, "cabinet/settings.html", {"form": form, "section": "settings", "swatches": ACCENT_SWATCHES})
