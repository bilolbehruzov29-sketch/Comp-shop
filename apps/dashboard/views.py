import datetime
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncDate
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from apps.catalog.models import Brand, Category, Product
from apps.core import roles
from apps.core.models import City
from apps.core.roles import ADMIN, COURIER, MANAGER, role_required
from apps.orders import services as order_services
from apps.orders.models import Delivery, Order, OrderItem, OrderStatus, PaymentMethod, PaymentStatus
from apps.payments import services as payment_services
from apps.payments.models import BankAccount

from .forms import (BankAccountForm, CategoryForm, CityForm, DeliveryForm, ImageFormSet, ProductForm, SpecFormSet,
                    StatusForm, UserRoleForm)

User = get_user_model()

ORDER_SORTS = {"new": "-created_at", "old": "created_at", "total_desc": "-total", "total_asc": "total"}
PRODUCT_SORTS = {"name": "name", "price": "price", "-price": "-price", "stock": "stock", "-sales": "-sales_count",
                 "-created": "-created_at"}


def _back(request, fallback):
    nxt = request.POST.get("next") or request.GET.get("next")
    if nxt and nxt.startswith("/") and not nxt.startswith("//"):
        return HttpResponseRedirect(nxt)
    return redirect(fallback)


# ---------------------------------------------------------------- overview
@role_required(MANAGER, COURIER)
def index(request):
    if not roles.has_role(request.user, MANAGER):
        return redirect("dashboard:deliveries")
    paid = Order.objects.filter(payment_status=PaymentStatus.CONFIRMED)
    today = timezone.localdate()
    start = today - datetime.timedelta(days=13)
    daily = dict(
        paid.filter(created_at__date__gte=start).annotate(d=TruncDate("created_at")).values("d")
        .annotate(s=Sum("total")).values_list("d", "s")
    )
    days = []
    peak = max([v for v in daily.values()] + [Decimal("1")])
    for i in range(14):
        d = start + datetime.timedelta(days=i)
        v = daily.get(d, Decimal("0"))
        days.append({"date": d, "value": v, "pct": int(v / peak * 100)})
    status_counts = dict(Order.objects.values_list("status").annotate(n=Count("id")))
    popular = (OrderItem.objects.exclude(order__status=OrderStatus.CANCELLED).filter(product__isnull=False)
               .values("product__name", "product__slug").annotate(qty=Sum("quantity"),
                                                                    revenue=Sum(F("unit_price") * F("quantity")))
               .order_by("-qty")[:6])
    ctx = {
        "stats": {
            "orders": Order.objects.count(),
            "orders_today": Order.objects.filter(created_at__date=today).count(),
            "revenue": paid.aggregate(s=Sum("total"))["s"] or 0,
            "revenue_month": paid.filter(created_at__date__gte=today.replace(day=1)).aggregate(s=Sum("total"))["s"]
            or 0,
            "users": User.objects.count(),
            "pending_receipts": Order.objects.filter(payment_status=PaymentStatus.PENDING_REVIEW).count(),
            "products": Product.objects.count(),
            "low_stock": Product.objects.filter(is_active=True, stock__lte=3).count(),
        },
        "days": days,
        "status_counts": [(s, label, status_counts.get(s, 0)) for s, label in OrderStatus.choices],
        "popular": popular,
        "new_orders": Order.objects.select_related("city").filter(
            status__in=[OrderStatus.NEW, OrderStatus.AWAITING_PAYMENT, OrderStatus.PAYMENT_REVIEW])[:8],
        "low_stock_items": Product.objects.filter(is_active=True, stock__lte=3).order_by("stock")[:6],
        "nav": "index",
    }
    return render(request, "dashboard/index.html", ctx)


# ------------------------------------------------------------------ orders
@role_required(MANAGER)
def orders(request):
    qs = Order.objects.select_related("city", "user")
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(number__icontains=q) | Q(phone__icontains=q) | Q(last_name__icontains=q) |
                       Q(first_name__icontains=q) | Q(email__icontains=q))
    for field in ("status", "payment_status", "payment_method"):
        if request.GET.get(field):
            qs = qs.filter(**{field: request.GET[field]})
    if request.GET.get("city"):
        qs = qs.filter(city_id=request.GET["city"])
    sort = request.GET.get("sort", "new")
    qs = qs.order_by(ORDER_SORTS.get(sort, "-created_at"))
    page = Paginator(qs, 20).get_page(request.GET.get("page"))
    return render(request, "dashboard/orders.html", {
        "page_obj": page, "orders": page.object_list, "statuses": OrderStatus.choices,
        "payment_statuses": PaymentStatus.choices, "methods": PaymentMethod.choices,
        "cities": City.objects.all(), "sort": sort, "q": q, "nav": "orders",
    })


@role_required(MANAGER, COURIER)
def order_detail(request, number):
    order = get_object_or_404(Order.objects.select_related("city", "user", "payment", "delivery__courier"),
                              number=number)
    is_manager = roles.has_role(request.user, MANAGER)
    if not is_manager and getattr(order, "delivery", None) and order.delivery.courier_id != request.user.pk:
        return redirect("dashboard:deliveries")
    choices = [(s, OrderStatus(s).label) for s in order_services.allowed_transitions(order, request.user)]
    singles, builds = order.grouped_items()
    return render(request, "dashboard/order_detail.html", {
        "order": order, "singles": singles, "builds": builds,
        "status_form": StatusForm(choices=choices) if choices else None,
        "delivery_form": DeliveryForm(instance=order.delivery) if is_manager else None,
        "history": order.history.select_related("changed_by"),
        "receipts": order.payment.receipts.select_related("reviewed_by"),
        "is_manager": is_manager,
        "can_mark_cash": order.payment_method == PaymentMethod.CASH_ON_DELIVERY
        and order.payment_status != PaymentStatus.CONFIRMED
        and order.status in (OrderStatus.HANDED_TO_COURIER, OrderStatus.IN_DELIVERY, OrderStatus.DELIVERED),
        "nav": "orders" if is_manager else "deliveries",
    })


@require_POST
@role_required(MANAGER, COURIER)
def order_status(request, number):
    order = get_object_or_404(Order, number=number)
    choices = [(s, s) for s in order_services.allowed_transitions(order, request.user)]
    form = StatusForm(request.POST, choices=choices)
    if form.is_valid():
        try:
            order_services.change_status(order, form.cleaned_data["status"], request.user,
                                         form.cleaned_data["comment"])
            messages.success(request, _("Order status updated."))
        except order_services.TransitionError as exc:
            messages.error(request, str(exc))
    else:
        messages.error(request, _("This status change is not allowed."))
    return _back(request, reverse("dashboard:order", args=[number]))


@require_POST
@role_required(MANAGER)
def order_payment(request, number):
    order = get_object_or_404(Order, number=number)
    action = request.POST.get("action")
    comment = request.POST.get("comment", "")[:500]
    try:
        if action == "confirm":
            payment_services.confirm_payment(order, request.user, comment)
            messages.success(request, _("Payment confirmed."))
        elif action == "reject":
            payment_services.reject_payment(order, request.user, comment)
            messages.warning(request, _("Payment rejected. The customer has been notified."))
    except order_services.TransitionError as exc:
        messages.error(request, str(exc))
    return _back(request, reverse("dashboard:order", args=[number]))


@require_POST
@role_required(MANAGER, COURIER)
def order_cash(request, number):
    order = get_object_or_404(Order, number=number)
    try:
        order_services.mark_cash_received(order, request.user, request.POST.get("comment", ""))
        messages.success(request, _("Cash payment marked as received."))
    except order_services.TransitionError as exc:
        messages.error(request, str(exc))
    return _back(request, "dashboard:deliveries")


@require_POST
@role_required(MANAGER)
def order_delivery(request, number):
    order = get_object_or_404(Order, number=number)
    form = DeliveryForm(request.POST, instance=order.delivery)
    if form.is_valid():
        delivery = form.save(commit=False)
        if delivery.courier_id and delivery.status == Delivery.Status.PENDING:
            delivery.status = Delivery.Status.ASSIGNED
        delivery.save()
        messages.success(request, _("Delivery details saved."))
    else:
        messages.error(request, _("Please check the delivery form."))
    return redirect("dashboard:order", number=number)


# ---------------------------------------------------------------- payments
@role_required(MANAGER)
def payments(request):
    qs = Order.objects.filter(payment_method=PaymentMethod.BANK_TRANSFER).select_related("payment", "city")
    state = request.GET.get("state", "pending")
    if state == "pending":
        qs = qs.filter(payment_status=PaymentStatus.PENDING_REVIEW)
    elif state in PaymentStatus.values:
        qs = qs.filter(payment_status=state)
    qs = qs.prefetch_related("payment__receipts").order_by("-updated_at")
    page = Paginator(qs, 15).get_page(request.GET.get("page"))
    return render(request, "dashboard/payments.html", {
        "page_obj": page, "orders": page.object_list, "state": state, "payment_statuses": PaymentStatus.choices,
        "nav": "payments"})


# --------------------------------------------------------------- deliveries
@role_required(MANAGER, COURIER)
def deliveries(request):
    qs = Delivery.objects.select_related("order__city", "courier").exclude(
        order__status__in=[OrderStatus.CANCELLED, OrderStatus.COMPLETED])
    if not roles.has_role(request.user, MANAGER):
        qs = qs.filter(courier=request.user)
    else:
        qs = qs.filter(order__status__in=[OrderStatus.CONFIRMED, OrderStatus.ASSEMBLING,
                                          OrderStatus.HANDED_TO_COURIER, OrderStatus.IN_DELIVERY,
                                          OrderStatus.DELIVERED])
    status = request.GET.get("status")
    if status:
        qs = qs.filter(status=status)
    return render(request, "dashboard/deliveries.html", {
        "deliveries": qs.order_by("scheduled_date", "order__created_at"), "statuses": Delivery.Status.choices,
        "nav": "deliveries"})


@role_required(ADMIN)
def cities(request):
    if request.method == "POST":
        city = get_object_or_404(City, pk=request.POST.get("id")) if request.POST.get("id") else None
        form = CityForm(request.POST, instance=city)
        if form.is_valid():
            form.save()
            messages.success(request, _("Saved."))
        else:
            messages.error(request, _("Please check the form."))
        return redirect("dashboard:cities")
    return render(request, "dashboard/cities.html", {"cities": City.objects.all(), "form": CityForm(),
                                                     "nav": "cities"})


# ----------------------------------------------------------------- catalog
@role_required(MANAGER)
def products(request):
    qs = Product.objects.select_related("category", "brand")
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(sku__icontains=q))
    if request.GET.get("category"):
        qs = qs.filter(category_id=request.GET["category"])
    if request.GET.get("brand"):
        qs = qs.filter(brand_id=request.GET["brand"])
    stock = request.GET.get("stock")
    if stock == "out":
        qs = qs.filter(stock=0)
    elif stock == "low":
        qs = qs.filter(stock__gt=0, stock__lte=3)
    if request.GET.get("active") in ("0", "1"):
        qs = qs.filter(is_active=request.GET["active"] == "1")
    sort = request.GET.get("sort", "-created")
    qs = qs.order_by(PRODUCT_SORTS.get(sort, "-created_at"))
    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    return render(request, "dashboard/products.html", {
        "page_obj": page, "products": page.object_list, "categories": Category.objects.all(),
        "brands": Brand.objects.all(), "sort": sort, "q": q, "nav": "products"})


@require_POST
@role_required(MANAGER)
def product_quick_update(request, pk):
    """Inline price / stock / visibility update from the product table."""
    product = get_object_or_404(Product, pk=pk)
    errors = []
    try:
        price = Decimal(request.POST.get("price", product.price))
        if price < 0:
            raise ValueError
        product.price = price
    except Exception:
        errors.append(_("Invalid price"))
    old = request.POST.get("old_price", "").strip()
    try:
        product.old_price = Decimal(old) if old else None
    except Exception:
        errors.append(_("Invalid old price"))
    try:
        product.stock = max(0, int(request.POST.get("stock", product.stock)))
    except ValueError:
        errors.append(_("Invalid stock"))
    product.is_active = request.POST.get("is_active") == "on"
    if errors:
        messages.error(request, "; ".join(errors))
    else:
        product.save(update_fields=["price", "old_price", "stock", "is_active", "updated_at"])
        messages.success(request, _("%(name)s updated.") % {"name": product.name})
    return _back(request, "dashboard:products")


@role_required(MANAGER)
def product_edit(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    images = ImageFormSet(request.POST or None, request.FILES or None, instance=product, prefix="img")
    specs = SpecFormSet(request.POST or None, instance=product, prefix="spec")
    if request.method == "POST" and form.is_valid() and images.is_valid() and specs.is_valid():
        with transaction.atomic():
            product = form.save()
            images.instance = specs.instance = product
            images.save()
            specs.save()
        messages.success(request, _("Product saved."))
        return redirect("dashboard:product_edit", pk=product.pk)
    return render(request, "dashboard/product_form.html", {
        "form": form, "images": images, "specs": specs, "product": product, "nav": "products"})


@role_required(MANAGER)
def categories(request):
    cats = Category.objects.annotate(n=Count("products")).order_by("group", "sort_order")
    return render(request, "dashboard/categories.html", {"categories": cats, "nav": "categories"})


@role_required(MANAGER)
def category_edit(request, pk=None):
    category = get_object_or_404(Category, pk=pk) if pk else None
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("Category saved."))
        return redirect("dashboard:categories")
    return render(request, "dashboard/category_form.html", {"form": form, "category": category,
                                                             "nav": "categories"})


# ------------------------------------------------------------------- users
@role_required(ADMIN)
def users(request):
    qs = User.objects.prefetch_related("groups").annotate(n_orders=Count("orders"))
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q) |
                       Q(phone__icontains=q))
    role = request.GET.get("role")
    if role in roles.GROUP_NAMES:
        qs = qs.filter(Q(groups__name=roles.GROUP_NAMES[role]) | (Q(is_superuser=True) if role == ADMIN else Q()))
    elif role == "customer":
        qs = qs.filter(groups__isnull=True, is_superuser=False)
    sort = request.GET.get("sort", "-date_joined")
    if sort not in ("-date_joined", "date_joined", "email", "-n_orders"):
        sort = "-date_joined"
    page = Paginator(qs.distinct().order_by(sort), 25).get_page(request.GET.get("page"))
    for u in page.object_list:
        r = roles.user_roles(u)
        u.role = ADMIN if ADMIN in r else MANAGER if MANAGER in r else COURIER if COURIER in r else ""
    return render(request, "dashboard/users.html", {"page_obj": page, "users": page.object_list, "q": q,
                                                     "role": role, "sort": sort, "role_form": UserRoleForm(),
                                                     "nav": "users"})


@require_POST
@role_required(ADMIN)
def user_update(request, pk):
    target = get_object_or_404(User, pk=pk)
    if target == request.user:
        messages.error(request, _("You cannot change your own role or status."))
        return _back(request, "dashboard:users")
    if target.is_superuser and not request.user.is_superuser:
        messages.error(request, _("You are not allowed to do this."))
        return _back(request, "dashboard:users")
    action = request.POST.get("action")
    if action == "toggle_active":
        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
    elif action == "role":
        form = UserRoleForm(request.POST)
        if form.is_valid():
            roles.ensure_groups()
            groups = Group.objects.filter(name__in=roles.GROUP_NAMES.values())
            target.groups.remove(*groups)
            role = form.cleaned_data["role"]
            if role:
                target.groups.add(Group.objects.get(name=roles.GROUP_NAMES[role]))
            target.is_staff = role == ADMIN or target.is_superuser
            target.save(update_fields=["is_staff"])
    messages.success(request, _("User %(email)s updated.") % {"email": target.email})
    return _back(request, "dashboard:users")


# ------------------------------------------------------------ bank details
@role_required(ADMIN)
def bank_accounts(request, pk=None):
    account = get_object_or_404(BankAccount, pk=pk) if pk else None
    form = BankAccountForm(request.POST or None, instance=account)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("Payment details saved."))
        return redirect("dashboard:bank_accounts")
    return render(request, "dashboard/bank_accounts.html", {
        "accounts": BankAccount.objects.all(), "form": form, "account": account, "nav": "bank"})
