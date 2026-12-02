import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.http import require_GET, require_POST

from apps.cart.services import add_build, get_cart
from apps.catalog.models import Product
from apps.core.templatetags.store import money

from .compatibility import MAX_RAM_KITS, analyze, candidate_conflicts, load_parts
from .models import SLOT_ORDER, PCBuild, PCBuildItem, Slot

SESSION_KEY = "builder_selection"


def _selection_from_session(request):
    data = request.session.get(SESSION_KEY) or {}
    return {"slots": data.get("slots", {}), "ram_qty": data.get("ram_qty", 1)}


def _parse_payload(request):
    try:
        payload = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        payload = {}
    slots = payload.get("slots") if isinstance(payload.get("slots"), dict) else {}
    slots = {k: v for k, v in slots.items() if k in SLOT_ORDER and v}
    return payload, slots, payload.get("ram_qty", 1)


def product_payload(p, slot=None):
    img = p.main_image
    return {
        "id": p.pk,
        "slot": slot or p.category.kind,
        "name": p.name,
        "brand": p.brand.name,
        "price": str(p.price),
        "price_display": money(p.price),
        "stock": p.stock,
        "power": p.power_draw,
        "url": p.get_absolute_url(),
        "image": img.image.url if img else static(p.illustration),
        "summary": p.short_description,
        "compat": p.compat,
        "color": p.accent_color,
        "model_url": p.model_3d.url if p.model_3d else "",
    }


def builder_page(request):
    selection = _selection_from_session(request)
    build_id = request.GET.get("build")
    editing = None
    if build_id and request.user.is_authenticated:
        editing = get_object_or_404(PCBuild, pk=build_id, user=request.user)
        selection = editing.selection()
        request.session[SESSION_KEY] = selection
    add = request.GET.get("add")
    if add:
        p = Product.objects.active().select_related("category").filter(pk=add).first()
        if p and p.category.kind in SLOT_ORDER:
            selection["slots"][p.category.kind] = p.pk
            request.session[SESSION_KEY] = selection
    icons = {"cpu": "bi-cpu", "gpu": "bi-gpu-card", "motherboard": "bi-motherboard", "ram": "bi-memory",
             "ssd": "bi-device-ssd", "psu": "bi-lightning-charge", "case": "bi-pc", "cooler": "bi-fan"}
    slots = [{"key": key, "label": str(Slot(key).label), "icon": icons[key]} for key in SLOT_ORDER]
    config = {
        "slots": slots,
        "initial": selection,
        "buildId": editing.pk if editing else None,
        "focusSlot": request.GET.get("slot") if request.GET.get("slot") in SLOT_ORDER else None,
        "maxRam": MAX_RAM_KITS,
        "urls": {
            "check": reverse("builder:check"),
            "options": reverse("builder:options", args=["__slot__"]),
            "addToCart": reverse("builder:add_to_cart"),
            "save": reverse("builder:save"),
            "reset": reverse("builder:reset"),
        },
        "i18n": {
            "choose": _("Not selected"), "watt": _("W"), "of": _("of"), "no_psu": _("Choose a power supply"),
            "all_ok": _("Choose components — compatibility is checked automatically."),
            "compatible": _("All selected components are compatible."),
            "fix_errors": _("Fix compatibility errors to continue."),
            "choose_required": _("Choose the required components: CPU, motherboard, memory, SSD, PSU, case."),
            "nothing_found": _("Nothing found"), "selected": _("Selected"), "out_of_stock": _("Out of stock"),
            "error": _("Something went wrong. Please try again."),
            "confirm_reset": _("Clear the whole build?"),
            "no_webgl": _("3D preview is not supported by this browser, but the configurator still works."),
        },
    }
    return render(request, "builder/builder.html", {"slots": slots, "config": config, "editing": editing,
                                                    "max_ram": MAX_RAM_KITS})


@require_GET
def api_options(request, slot):
    """Products for a slot with compatibility flags against the current selection."""
    if slot not in SLOT_ORDER:
        return JsonResponse({"error": "unknown slot"}, status=400)
    selection = _selection_from_session(request)
    parts = load_parts(selection["slots"])
    parts.pop(slot, None)
    qs = Product.objects.active().filter(category__kind=slot).select_related("category", "brand").prefetch_related(
        "images").order_by("price")
    sort = request.GET.get("sort")
    if sort == "price_desc":
        qs = qs.order_by("-price")
    elif sort == "popular":
        qs = qs.order_by("-sales_count")
    items = []
    for p in qs[:60]:
        data = product_payload(p, slot)
        conflicts = candidate_conflicts(slot, p, parts, selection.get("ram_qty", 1))
        data["compatible"] = not conflicts
        data["conflicts"] = [c.message for c in conflicts]
        data["in_stock"] = p.stock > 0
        items.append(data)
    items.sort(key=lambda d: (not d["compatible"], not d["in_stock"]))
    return JsonResponse({"slot": slot, "items": items})


@require_POST
def api_check(request):
    """Validate the selection, remember it in the session and return a report."""
    _payload, slots, ram_qty = _parse_payload(request)
    report = analyze(slots, ram_qty)
    request.session[SESSION_KEY] = {"slots": {s: p.pk for s, p in report.parts.items()}, "ram_qty": report.ram_qty}
    data = report.as_dict()
    data["total_display"] = money(report.total)
    data["ram_qty"] = report.ram_qty
    data["parts"] = {slot: product_payload(p, slot) for slot, p in report.parts.items()}
    data["suggested_psu"] = product_payload(report.suggested_psu, "psu") if report.suggested_psu else None
    return JsonResponse(data)


def _create_build(report, *, user, session_key, name, status):
    build = PCBuild.objects.create(user=user, session_key=session_key or "", name=name[:100], status=status,
                                   total_power=report.power)
    PCBuildItem.objects.bulk_create([
        PCBuildItem(build=build, slot=slot, product=p, quantity=report.ram_qty if slot == "ram" else 1,
                    price_snapshot=p.price)
        for slot, p in report.parts.items()
    ])
    return build


def _default_name(report):
    cpu, gpu = report.parts.get("cpu"), report.parts.get("gpu")
    bits = [p.name.split(" ", 1)[-1] for p in (cpu, gpu) if p]
    return _("My PC") + (": " + " + ".join(bits) if bits else "")


@require_POST
def api_add_to_cart(request):
    payload, slots, ram_qty = _parse_payload(request)
    report = analyze(slots, ram_qty, suggest=False)
    if not report.is_complete:
        return JsonResponse({"ok": False, "message": _("Choose all required components first.")}, status=400)
    if not report.can_order:
        return JsonResponse({"ok": False, "message": _("Fix compatibility errors before adding the build to cart.")},
                            status=400)
    cart = get_cart(request)
    name = (payload.get("name") or "").strip() or _default_name(report)
    with transaction.atomic():
        build = _create_build(report, user=request.user if request.user.is_authenticated else None,
                              session_key=request.session.session_key, name=name, status=PCBuild.Status.IN_CART)
        add_build(cart, build)
    return JsonResponse({"ok": True, "message": _("The build has been added to your cart."),
                         "redirect": reverse("cart:detail"), "count": cart.count})


@require_POST
def api_save(request):
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "message": _("Sign in to save builds."),
                             "login": reverse("account_login") + "?next=" + reverse("builder:page")}, status=401)
    payload, slots, ram_qty = _parse_payload(request)
    report = analyze(slots, ram_qty, suggest=False)
    if not report.parts:
        return JsonResponse({"ok": False, "message": _("The build is empty.")}, status=400)
    name = (payload.get("name") or "").strip() or _default_name(report)
    build_id = payload.get("build_id")
    with transaction.atomic():
        if build_id:
            build = get_object_or_404(PCBuild, pk=build_id, user=request.user, status=PCBuild.Status.SAVED)
            build.items.all().delete()
            build.name, build.total_power = name[:100], report.power
            build.save()
            PCBuildItem.objects.bulk_create([
                PCBuildItem(build=build, slot=s, product=p, quantity=report.ram_qty if s == "ram" else 1,
                            price_snapshot=p.price) for s, p in report.parts.items()])
        else:
            build = _create_build(report, user=request.user, session_key="", name=name,
                                  status=PCBuild.Status.SAVED)
    return JsonResponse({"ok": True, "build_id": build.pk, "message": _("Build saved to your account.")})


@require_POST
def api_reset(request):
    request.session.pop(SESSION_KEY, None)
    return JsonResponse({"ok": True})


@login_required
def my_builds(request):
    builds = request.user.pc_builds.exclude(status=PCBuild.Status.IN_CART).prefetch_related(
        "items__product__category")
    return render(request, "cabinet/builds.html", {"builds": builds, "section": "builds"})


@login_required
@require_POST
def build_delete(request, pk):
    build = get_object_or_404(PCBuild, pk=pk, user=request.user, status=PCBuild.Status.SAVED)
    build.delete()
    messages.info(request, _("Build deleted."))
    return redirect("builder:mine")


@login_required
@require_POST
def build_to_cart(request, pk):
    src = get_object_or_404(PCBuild, pk=pk, user=request.user)
    report = analyze(src.selection()["slots"], src.selection()["ram_qty"], suggest=False)
    if not report.is_complete or not report.can_order:
        messages.error(request, _("This build has compatibility or availability problems. Open it in the configurator."))
        return redirect("builder:mine")
    build = _create_build(report, user=request.user, session_key="", name=src.name, status=PCBuild.Status.IN_CART)
    add_build(get_cart(request), build)
    messages.success(request, _("The build has been added to your cart."))
    return redirect("cart:detail")
