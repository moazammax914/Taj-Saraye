"""Role-based access control helpers."""
from functools import wraps
from urllib.parse import urljoin, urlparse

from flask import abort, request
from flask_login import current_user, login_required


def roles_required(*roles):
    """Allow only authenticated users whose role is in ``roles`` (else 403)."""

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator


staff_required = roles_required("staff", "admin")
admin_required = roles_required("admin")


def is_safe_redirect(target: str) -> bool:
    """Prevent open-redirect attacks via the ?next= parameter."""
    if not target:
        return False
    host = urlparse(request.host_url)
    dest = urlparse(urljoin(request.host_url, target))
    return dest.scheme in ("http", "https") and host.netloc == dest.netloc
