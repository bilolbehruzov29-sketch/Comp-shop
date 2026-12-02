"""Staff roles: administrator, manager and delivery courier.

Roles are implemented with Django groups so that they can be managed in
the dashboard.  Superusers always count as administrators.
"""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

ADMIN = "admin"
MANAGER = "manager"
COURIER = "courier"

GROUP_NAMES = {
    ADMIN: "Administrators",
    MANAGER: "Managers",
    COURIER: "Couriers",
}


def user_roles(user) -> set[str]:
    if not user or not user.is_authenticated or not user.is_active:
        return set()
    cached = getattr(user, "_techstore_roles", None)
    if cached is not None:
        return cached
    roles = set()
    if user.is_superuser:
        roles.add(ADMIN)
    names = set(user.groups.values_list("name", flat=True))
    for role, group in GROUP_NAMES.items():
        if group in names:
            roles.add(role)
    user._techstore_roles = roles
    return roles


def has_role(user, *roles) -> bool:
    owned = user_roles(user)
    if ADMIN in owned:
        return True
    return bool(owned.intersection(roles))


def is_staff_member(user) -> bool:
    return bool(user_roles(user))


def role_required(*roles):
    """View decorator: allow only users that have one of ``roles``.

    Administrators are always allowed.
    """

    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not has_role(request.user, *roles):
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapper

    return decorator


def ensure_groups():
    from django.contrib.auth.models import Group

    for name in GROUP_NAMES.values():
        Group.objects.get_or_create(name=name)
