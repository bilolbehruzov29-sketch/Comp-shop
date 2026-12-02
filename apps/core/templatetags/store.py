from decimal import Decimal, InvalidOperation

from django import template
from django.utils.translation import gettext as _

from apps.core.validators import format_phone

register = template.Library()


@register.filter
def money(value):
    """Format a price in Tajik somoni: 12 345 TJS."""
    try:
        value = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return value
    whole = int(value.quantize(Decimal("1")))
    text = f"{whole:,}".replace(",", " ")
    return f"{text} {_('TJS')}"


@register.filter
def phone(value):
    return format_phone(value)


@register.filter
def stars(value):
    """Return a list of 'full'/'half'/'empty' for 5 rating stars."""
    try:
        v = float(value or 0)
    except (TypeError, ValueError):
        v = 0
    out = []
    for i in range(1, 6):
        if v >= i - 0.25:
            out.append("full")
        elif v >= i - 0.75:
            out.append("half")
        else:
            out.append("empty")
    return out


@register.simple_tag(takes_context=True)
def query_transform(context, **kwargs):
    """Replace GET parameters while keeping the rest (for pagination/sorting)."""
    params = context["request"].GET.copy()
    for k, v in kwargs.items():
        if v is None or v == "":
            params.pop(k, None)
        else:
            params[k] = v
    return params.urlencode()


@register.filter
def get_item(mapping, key):
    try:
        return mapping.get(key)
    except AttributeError:
        return None


@register.filter
def bs(field, extra=""):
    """Render a bound field's widget with Bootstrap classes."""
    from django import forms

    widget = field.field.widget
    if isinstance(widget, forms.CheckboxInput):
        cls = "form-check-input"
    elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
        cls = "form-select"
    else:
        cls = "form-control"
    if field.errors:
        cls += " is-invalid"
    existing = widget.attrs.get("class", "")
    return field.as_widget(attrs={"class": f"{existing} {cls} {extra}".strip()})


@register.filter
def widget_type(field):
    return field.field.widget.__class__.__name__.lower()
