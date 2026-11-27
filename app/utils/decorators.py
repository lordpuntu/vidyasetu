"""
VidyaSetu – Role-based access decorators.
All authorization is enforced server-side.
"""
from functools import wraps

from flask import abort, flash, redirect, url_for
from flask_login import current_user


def role_required(*role_names: str):
    """Restrict a route to users with one of the specified roles."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for("auth.login"))
            if not current_user.has_role(*role_names):
                abort(403)
            if not current_user.is_active:
                flash("Your account has been deactivated. Please contact support.", "danger")
                return redirect(url_for("auth.login"))
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def student_required(f):
    """Allow only students."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        if not current_user.is_student:
            abort(403)
        if not current_user.is_active:
            flash("Your account has been deactivated.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function


def staff_required(f):
    """Allow any staff member (teacher, school_admin, super_admin)."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        if not current_user.is_staff:
            abort(403)
        if not current_user.is_active:
            flash("Your account has been deactivated.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function


def school_admin_required(f):
    """Allow school administrators and super administrators."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        if not current_user.has_role("school_admin", "super_admin"):
            abort(403)
        if not current_user.is_active:
            flash("Your account has been deactivated.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function


def super_admin_required(f):
    """Allow only super administrators."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        if not current_user.is_super_admin:
            abort(403)
        if not current_user.is_active:
            flash("Your account has been deactivated.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function
