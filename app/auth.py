from functools import wraps
from typing import Callable, Optional

from flask import abort, g, redirect, request, session, url_for

from .models import Role, User


def load_logged_in_user() -> None:
    user_id = session.get("user_id")
    g.user = User.query.get(user_id) if user_id else None


def login_required(role: Optional[Role] = None) -> Callable:
    def decorator(view: Callable) -> Callable:
        @wraps(view)
        def wrapped_view(**kwargs):
            if g.user is None:
                return redirect(url_for("views.login", next=request.url))

            if role and g.user.role != role:
                abort(403)

            return view(**kwargs)

        return wrapped_view

    return decorator
