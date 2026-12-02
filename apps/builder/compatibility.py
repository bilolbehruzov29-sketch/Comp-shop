"""PC configurator compatibility engine.

Works on machine-readable ``Product.compat`` attributes:

cpu          socket, tdp, cores, threads, igpu (bool), box_cooler (bool)
motherboard  socket, memory_type, form_factor, ram_slots, m2_slots, max_ram_gb
ram          memory_type, modules (sticks in a kit), capacity_gb (kit), speed
gpu          length_mm, tdp, recommended_psu
ssd          interface ("nvme" | "sata")
psu          wattage
case         form_factors [list], max_gpu_length, max_cooler_height, radiators [list mm]
cooler       type ("air" | "aio"), sockets [list], tdp_rating, height_mm, radiator_mm
"""
import math
from dataclasses import asdict, dataclass, field
from decimal import Decimal

from django.utils.translation import gettext as _

from apps.catalog.models import Product

from .models import SLOT_ORDER

REQUIRED_SLOTS = ["cpu", "motherboard", "ram", "ssd", "psu", "case"]
MAX_RAM_KITS = 4

# Static draw of parts not covered by product.power_draw (fans, USB, etc.)
BASE_OVERHEAD_W = 30
PSU_HEADROOM = 1.35


@dataclass
class Issue:
    level: str  # "error" | "warning" | "info"
    code: str
    message: str
    slots: list = field(default_factory=list)


@dataclass
class BuildReport:
    parts: dict
    ram_qty: int
    total: Decimal
    power: int
    recommended_psu: int
    issues: list
    suggested_psu: Product | None = None

    @property
    def errors(self):
        return [i for i in self.issues if i.level == "error"]

    @property
    def is_complete(self):
        return not [i for i in self.issues if i.code.startswith("missing_")]

    @property
    def can_order(self):
        return not self.errors

    def as_dict(self):
        return {
            "total": str(self.total),
            "power": self.power,
            "recommended_psu": self.recommended_psu,
            "issues": [asdict(i) for i in self.issues],
            "can_order": self.can_order,
            "is_complete": self.is_complete,
            "error_count": len(self.errors),
        }


def _c(product, key, default=None):
    if product is None:
        return default
    return (product.compat or {}).get(key, default)


def load_parts(slots: dict) -> dict:
    """Map slot -> Product from a {slot: product_id} dict (ignores unknown/inactive)."""
    ids = {}
    for slot, pid in (slots or {}).items():
        if slot in SLOT_ORDER and pid:
            try:
                ids[slot] = int(pid)
            except (TypeError, ValueError):
                continue
    products = Product.objects.active().select_related("category", "brand").prefetch_related("images").in_bulk(
        ids.values()
    )
    parts = {}
    for slot, pid in ids.items():
        p = products.get(pid)
        if p is not None and p.category.kind == slot:
            parts[slot] = p
    return parts


def estimate_power(parts: dict, ram_qty: int) -> int:
    watts = BASE_OVERHEAD_W
    for slot, p in parts.items():
        if slot == "psu" or slot == "case":
            continue
        draw = p.power_draw or 0
        if slot == "ram":
            draw *= max(1, ram_qty)
        watts += draw
    return int(watts)


def recommended_wattage(power: int, gpu=None) -> int:
    rec = int(math.ceil(power * PSU_HEADROOM / 50.0) * 50)
    rec = max(rec, 450)
    gpu_rec = _c(gpu, "recommended_psu", 0) or 0
    return max(rec, int(gpu_rec))


def check_pair_issues(parts: dict, ram_qty: int) -> list[Issue]:
    issues: list[Issue] = []
    cpu, mb, ram = parts.get("cpu"), parts.get("motherboard"), parts.get("ram")
    gpu, ssd, psu = parts.get("gpu"), parts.get("ssd"), parts.get("psu")
    case, cooler = parts.get("case"), parts.get("cooler")

    if cpu and mb and _c(cpu, "socket") != _c(mb, "socket"):
        issues.append(Issue("error", "socket_mismatch",
            _("Processor socket %(cpu)s does not match motherboard socket %(mb)s.")
            % {"cpu": _c(cpu, "socket"), "mb": _c(mb, "socket")}, ["cpu", "motherboard"]))

    if ram and mb and _c(ram, "memory_type") != _c(mb, "memory_type"):
        issues.append(Issue("error", "memory_type_mismatch",
            _("Memory type %(ram)s is not supported by the motherboard (%(mb)s).")
            % {"ram": _c(ram, "memory_type"), "mb": _c(mb, "memory_type")}, ["ram", "motherboard"]))

    if ram and mb:
        sticks = (_c(ram, "modules", 1) or 1) * ram_qty
        slots = _c(mb, "ram_slots", 4) or 4
        if sticks > slots:
            issues.append(Issue("error", "ram_slots",
                _("Too many memory modules: %(n)s, the motherboard has %(s)s slots.") % {"n": sticks, "s": slots},
                ["ram", "motherboard"]))
        total_gb = (_c(ram, "capacity_gb", 0) or 0) * ram_qty
        max_gb = _c(mb, "max_ram_gb", 0) or 0
        if max_gb and total_gb > max_gb:
            issues.append(Issue("error", "ram_capacity",
                _("Total memory %(t)s GB exceeds the motherboard maximum of %(m)s GB.") % {"t": total_gb, "m": max_gb},
                ["ram", "motherboard"]))

    if mb and case:
        ff = _c(mb, "form_factor")
        supported = _c(case, "form_factors", []) or []
        if ff and supported and ff not in supported:
            issues.append(Issue("error", "form_factor",
                _("The %(ff)s motherboard does not fit in this case (supports: %(list)s).")
                % {"ff": ff, "list": ", ".join(supported)}, ["motherboard", "case"]))

    if gpu and case:
        length, max_len = _c(gpu, "length_mm", 0) or 0, _c(case, "max_gpu_length", 0) or 0
        if max_len and length > max_len:
            issues.append(Issue("error", "gpu_length",
                _("The graphics card (%(l)s mm) is longer than the case allows (%(m)s mm).") % {"l": length, "m": max_len},
                ["gpu", "case"]))

    if ssd and mb and _c(ssd, "interface") == "nvme" and not (_c(mb, "m2_slots", 0) or 0):
        issues.append(Issue("error", "no_m2",
            _("The motherboard has no M.2 slot for an NVMe SSD."), ["ssd", "motherboard"]))

    if cooler and cpu:
        sockets = _c(cooler, "sockets", []) or []
        if sockets and _c(cpu, "socket") not in sockets:
            issues.append(Issue("error", "cooler_socket",
                _("The cooler does not support socket %(s)s.") % {"s": _c(cpu, "socket")}, ["cooler", "cpu"]))
        rating, tdp = _c(cooler, "tdp_rating", 0) or 0, _c(cpu, "tdp", 0) or 0
        if rating and tdp and rating < tdp:
            issues.append(Issue("warning", "cooler_tdp",
                _("The cooler is rated for %(r)s W, the processor can dissipate up to %(t)s W — expect throttling.")
                % {"r": rating, "t": tdp}, ["cooler", "cpu"]))

    if cooler and case:
        if _c(cooler, "type") == "air":
            h, max_h = _c(cooler, "height_mm", 0) or 0, _c(case, "max_cooler_height", 0) or 0
            if max_h and h > max_h:
                issues.append(Issue("error", "cooler_height",
                    _("The cooler (%(h)s mm) is taller than the case allows (%(m)s mm).") % {"h": h, "m": max_h},
                    ["cooler", "case"]))
        else:
            rad = _c(cooler, "radiator_mm", 0) or 0
            supported = _c(case, "radiators", []) or []
            if rad and supported and rad not in supported:
                issues.append(Issue("error", "radiator",
                    _("The case does not support a %(r)s mm radiator.") % {"r": rad}, ["cooler", "case"]))
    return issues


def analyze(slots: dict, ram_qty: int = 1, *, suggest=True) -> BuildReport:
    try:
        ram_qty = int(ram_qty or 1)
    except (TypeError, ValueError):
        ram_qty = 1
    ram_qty = min(max(ram_qty, 1), MAX_RAM_KITS)
    parts = load_parts(slots)
    issues = check_pair_issues(parts, ram_qty)

    cpu, gpu, psu = parts.get("cpu"), parts.get("gpu"), parts.get("psu")
    power = estimate_power(parts, ram_qty)
    rec = recommended_wattage(power, gpu)

    if psu:
        watt = _c(psu, "wattage", 0) or 0
        if watt < power:
            issues.append(Issue("error", "psu_too_weak",
                _("The power supply (%(w)s W) is weaker than the estimated consumption (%(p)s W).")
                % {"w": watt, "p": power}, ["psu"]))
        elif watt < rec:
            issues.append(Issue("warning", "psu_low_headroom",
                _("The power supply (%(w)s W) has little headroom. Recommended: %(r)s W or more.")
                % {"w": watt, "r": rec}, ["psu"]))

    if cpu and not gpu and not _c(cpu, "igpu", False):
        issues.append(Issue("error", "no_video",
            _("This processor has no integrated graphics — add a graphics card."), ["gpu", "cpu"]))
    if cpu and not parts.get("cooler") and not _c(cpu, "box_cooler", False):
        issues.append(Issue("error", "missing_cooler",
            _("This processor is sold without a cooler — choose a cooling system."), ["cooler"]))

    for slot in REQUIRED_SLOTS:
        if slot not in parts:
            issues.append(Issue("info", f"missing_{slot}", _("Choose a component: %(slot)s.")
                % {"slot": _slot_label(slot)}, [slot]))

    for slot, p in parts.items():
        qty = ram_qty if slot == "ram" else 1
        if p.stock < qty:
            issues.append(Issue("error", "out_of_stock",
                _("%(name)s is out of stock.") % {"name": p.name}, [slot]))

    total = sum((p.price * (ram_qty if s == "ram" else 1) for s, p in parts.items()), Decimal("0"))
    report = BuildReport(parts=parts, ram_qty=ram_qty, total=total, power=power, recommended_psu=rec, issues=issues)
    if suggest:
        report.suggested_psu = suggest_psu(rec, exclude=psu)
        if psu and (_c(psu, "wattage", 0) or 0) >= rec:
            report.suggested_psu = None
    return report


def suggest_psu(min_watt: int, exclude=None):
    qs = Product.objects.active().in_stock().filter(category__kind="psu", compat__wattage__gte=min_watt)
    if exclude is not None:
        qs = qs.exclude(pk=exclude.pk)
    return qs.order_by("price").first()


def candidate_conflicts(slot: str, candidate: Product, parts: dict, ram_qty: int) -> list[Issue]:
    """Errors that would appear if ``candidate`` were put into ``slot``."""
    trial = dict(parts)
    trial[slot] = candidate
    return [i for i in check_pair_issues(trial, ram_qty) if i.level == "error" and slot in i.slots]


def _slot_label(slot):
    from .models import Slot

    return str(Slot(slot).label)
