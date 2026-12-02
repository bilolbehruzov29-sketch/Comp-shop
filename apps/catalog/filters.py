"""Catalog filtering, faceting and sorting."""
from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.utils.translation import gettext_lazy as _

# Facets on Product.compat attributes, per category kind
FACETS = {
    "cpu": [("socket", _("Socket")), ("cores", _("Cores"))],
    "gpu": [("chipset", _("GPU vendor")), ("vram_gb", _("Video memory, GB"))],
    "motherboard": [("socket", _("Socket")), ("form_factor", _("Form factor")), ("memory_type", _("Memory type"))],
    "ram": [("memory_type", _("Memory type")), ("capacity_gb", _("Kit capacity, GB"))],
    "ssd": [("interface", _("Interface")), ("capacity_gb", _("Capacity, GB"))],
    "hdd": [("capacity_gb", _("Capacity, GB")), ("rpm", _("Spindle speed, rpm"))],
    "psu": [("wattage", _("Power, W")), ("efficiency", _("Certificate"))],
    "case": [("case_type", _("Case type"))],
    "cooler": [("type", _("Cooler type"))],
    "monitor": [("diagonal", _("Diagonal")), ("refresh_rate", _("Refresh rate, Hz")), ("panel", _("Panel"))],
    "keyboard": [("switch_type", _("Switches")), ("connection", _("Connection"))],
    "mouse": [("connection", _("Connection"))],
    "laptop": [("ram_gb", _("Memory, GB")), ("screen", _("Screen"))],
    "gaming_laptop": [("gpu_model", _("Graphics")), ("ram_gb", _("Memory, GB"))],
    "gaming_pc": [("gpu_model", _("Graphics")), ("ram_gb", _("Memory, GB"))],
    "office_pc": [("ram_gb", _("Memory, GB"))],
    "workstation": [("ram_gb", _("Memory, GB"))],
}

SORTS = {
    "popular": ("-sales_count", "-rating"),
    "new": ("-created_at",),
    "price_asc": ("price",),
    "price_desc": ("-price",),
    "rating": ("-rating", "-reviews_count"),
}
SORT_LABELS = [
    ("popular", _("Popular")),
    ("new", _("Newest")),
    ("price_asc", _("Cheaper first")),
    ("price_desc", _("More expensive first")),
    ("rating", _("Top rated")),
]


def _coerce(value: str):
    v = value.strip()
    if v.isdigit():
        return int(v)
    return v


def _decimal(value):
    try:
        return Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return None


def search_q(term: str) -> Q:
    q = Q()
    for word in term.split()[:6]:
        w = Q(name__icontains=word) | Q(sku__icontains=word) | Q(brand__name__icontains=word)
        for lang in ("tg", "ru", "en"):
            w |= Q(**{f"short_description_{lang}__icontains": word}) | Q(**{f"category__name_{lang}__icontains": word})
        q &= w
    return q


def facet_values(queryset, kind):
    """Return [(key, label, [values...])] for the given kind."""
    result = []
    defs = FACETS.get(kind, [])
    if not defs:
        return result
    rows = list(queryset.values_list("compat", flat=True))
    for key, label in defs:
        values = {row.get(key) for row in rows if isinstance(row, dict) and row.get(key) not in (None, "", [])}
        values = [v for v in values if isinstance(v, (str, int, float))]
        if len(values) > 1:
            result.append((key, label, sorted(values, key=lambda x: (isinstance(x, str), x))))
    return result


def apply_filters(queryset, params, kind=None):
    """Apply GET-parameter filters. Returns (queryset, active_state)."""
    state = {"brands": params.getlist("brand"), "facets": {}}
    term = (params.get("q") or "").strip()[:100]
    if term:
        queryset = queryset.filter(search_q(term))
    if state["brands"]:
        queryset = queryset.filter(brand__slug__in=state["brands"])
    pmin, pmax = _decimal(params.get("price_min")), _decimal(params.get("price_max"))
    if pmin is not None:
        queryset = queryset.filter(price__gte=pmin)
    if pmax is not None:
        queryset = queryset.filter(price__lte=pmax)
    if params.get("in_stock"):
        queryset = queryset.filter(stock__gt=0)
    if params.get("special"):
        queryset = queryset.filter(old_price__isnull=False)
    if kind:
        for key, _label in FACETS.get(kind, []):
            values = [v for v in params.getlist(f"f_{key}") if v][:20]
            if values:
                q = Q()
                for v in values:
                    q |= Q(**{f"compat__{key}": _coerce(v)})
                queryset = queryset.filter(q)
                state["facets"][key] = values
    sort = params.get("sort") if params.get("sort") in SORTS else "popular"
    state.update(q=term, price_min=params.get("price_min", ""), price_max=params.get("price_max", ""),
                 in_stock=bool(params.get("in_stock")), special=bool(params.get("special")), sort=sort)
    return queryset.order_by(*SORTS[sort], "pk"), state
