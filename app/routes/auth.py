"""
VidyaSetu – Authentication routes.
Handles login, logout, registration, password reset.
"""
from __future__ import annotations

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user

from extensions import db
from app.models.user import User, Role
from app.models.audit import AuditLog
from app.forms.auth_forms import (
    LoginForm,
    StudentRegistrationForm,
    PasswordResetRequestForm,
    PasswordResetForm,
)
from app.utils.helpers import get_client_ip, get_user_agent

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return _redirect_after_login(current_user)

    form = LoginForm()
    if form.validate_on_submit():
        login_input = form.login.data.strip()
        # Accept username or email
        user = (
            User.query.filter(
                (User.email == login_input.lower()) | (User.username == login_input)
            ).first()
        )

        max_attempts = current_app.config.get("LOGIN_MAX_ATTEMPTS", 5)
        lockout_minutes = current_app.config.get("LOGIN_LOCKOUT_MINUTES", 15)

        if user and user.is_locked:
            flash(
                f"Your account is temporarily locked due to too many failed attempts. "
                f"Please try again in {lockout_minutes} minutes.",
                "danger",
            )
            return render_template("auth/login.html", form=form)

        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash("Your account has been deactivated. Please contact support.", "danger")
                return render_template("auth/login.html", form=form)

            login_user(user, remember=form.remember_me.data)
            user.record_login(ip_address=get_client_ip())

            AuditLog.log(
                action="LOGIN",
                user_id=user.id,
                entity_type="User",
                entity_id=user.id,
                ip_address=get_client_ip(),
                user_agent=get_user_agent(),
            )
            db.session.commit()

            flash(f"Welcome back, {user.first_name}!", "success")

            # Respect the original destination
            next_page = request.args.get("next")
            if next_page and next_page.startswith("/"):
                return redirect(next_page)
            return _redirect_after_login(user)
        else:
            # Failed login
            if user:
                user.record_failed_login(max_attempts, lockout_minutes)
                AuditLog.log(
                    action="LOGIN_FAILED",
                    user_id=user.id,
                    entity_type="User",
                    entity_id=user.id,
                    ip_address=get_client_ip(),
                    user_agent=get_user_agent(),
                )
                db.session.commit()
                remaining = max(0, max_attempts - user.failed_login_attempts)
                if remaining > 0:
                    flash(
                        f"Incorrect password. {remaining} attempt(s) remaining before lockout.",
                        "danger",
                    )
                else:
                    flash(
                        f"Too many failed attempts. Account locked for {lockout_minutes} minutes.",
                        "danger",
                    )
            else:
                flash("Invalid username or password.", "danger")

    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return _redirect_after_login(current_user)

    form = StudentRegistrationForm()
    if form.validate_on_submit():
        student_role = Role.get_by_name("student")
        if not student_role:
            flash("System configuration error. Please contact support.", "danger")
            return render_template("auth/register.html", form=form)

        user = User(
            first_name=form.first_name.data.strip(),
            last_name=form.last_name.data.strip(),
            username=form.username.data.strip(),
            email=form.email.data.strip().lower(),
            mobile=form.mobile.data.strip() if form.mobile.data else None,
            role_id=student_role.id,
            preferred_language=form.preferred_language.data,
            is_active=True,
        )

        # Class assignment (placeholder – Class model added in Phase 2)
        # Store class_id directly for now; full FK constraint added in Phase 2
        class_val = form.class_id.data
        if class_val and class_val.isdigit():
            user.class_id = None  # Will be linked to Class model in Phase 2
            # Store raw class number in session for Phase 2 migration
            session["reg_class"] = int(class_val)

        stream_val = form.stream.data
        if stream_val and stream_val != "na":
            user.stream = stream_val

        user.set_password(form.password.data)

        db.session.add(user)

        AuditLog.log(
            action="USER_REGISTERED",
            user_id=None,
            entity_type="User",
            new_values={"username": user.username, "email": user.email},
            ip_address=get_client_ip(),
            user_agent=get_user_agent(),
        )

        db.session.commit()

        # Update audit log with new user id
        audit = AuditLog.query.filter_by(
            action="USER_REGISTERED", entity_type="User"
        ).order_by(AuditLog.id.desc()).first()
        if audit:
            audit.user_id = user.id
            audit.entity_id = user.id
            db.session.commit()

        flash(
            "Account created successfully! Please log in.",
            "success",
        )
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    user_name = current_user.first_name
    AuditLog.log(
        action="LOGOUT",
        user_id=current_user.id,
        entity_type="User",
        entity_id=current_user.id,
        ip_address=get_client_ip(),
        user_agent=get_user_agent(),
    )
    db.session.commit()
    logout_user()
    flash(f"You have been signed out. Goodbye, {user_name}!", "info")
    return redirect(url_for("public.index"))


@auth_bp.route("/password-reset-request", methods=["GET", "POST"])
def password_reset_request():
    if current_user.is_authenticated:
        return _redirect_after_login(current_user)

    form = PasswordResetRequestForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        # Always show the same message – do not reveal whether email exists
        flash(
            "If that email address is registered, a password reset link has been sent. "
            "Please check your inbox.",
            "info",
        )
        if user:
            expiry = current_app.config.get("PASSWORD_RESET_EXPIRY_HOURS", 24)
            token = user.generate_reset_token(expiry_hours=expiry)
            db.session.commit()
            # TODO Phase 2: Send email with token
            # For now, show token in dev mode
            if current_app.debug:
                flash(
                    f"[DEV MODE] Password reset link: "
                    f"{url_for('auth.password_reset', token=token, _external=True)}",
                    "warning",
                )
        return redirect(url_for("auth.login"))

    return render_template("auth/password_reset_request.html", form=form)


@auth_bp.route("/password-reset/<token>", methods=["GET", "POST"])
def password_reset(token: str):
    if current_user.is_authenticated:
        return _redirect_after_login(current_user)

    user = User.query.filter_by(password_reset_token=token).first()
    if not user or not user.is_reset_token_valid(token):
        flash("This password reset link is invalid or has expired.", "danger")
        return redirect(url_for("auth.password_reset_request"))

    form = PasswordResetForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        user.clear_reset_token()
        AuditLog.log(
            action="PASSWORD_RESET",
            user_id=user.id,
            entity_type="User",
            entity_id=user.id,
            ip_address=get_client_ip(),
            user_agent=get_user_agent(),
        )
        db.session.commit()
        flash("Your password has been reset. Please log in with your new password.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/password_reset.html", form=form, token=token)


def _redirect_after_login(user: User):
    """Redirect to the appropriate dashboard based on role."""
    if user.is_staff:
        return redirect(url_for("staff.dashboard"))
    return redirect(url_for("student.dashboard"))
