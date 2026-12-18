"""Role-based access decorators for custom dashboards."""

from functools import wraps

from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def role_required(*roles):
    """Allow access only to users with one of the given roles (superuser bypasses)."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            profile = getattr(request.user, "profile", None)
            role = profile.role if profile else None

            if role not in roles:
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
