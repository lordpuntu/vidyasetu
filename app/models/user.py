"""
VidyaSetu – User and Role models.

Roles:
  student       – default for self-registered learners
  teacher       – uploads resources, views limited student data
  school_admin  – approves resources, manages a school
  super_admin   – full platform access
"""
from __future__ import annotations

import hashlib
import os
from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db


# ── Role ──────────────────────────────────────────────────────────────────────

class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    is_staff = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    users = db.relationship("User", back_populates="role", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<Role {self.name}>"

    @staticmethod
    def get_by_name(name: str) -> Role | None:
        return Role.query.filter_by(name=name).first()

    @staticmethod
    def seed_roles() -> None:
        """Insert default roles if they do not exist."""
        defaults = [
            {
                "name": "student",
                "display_name": "Student",
                "description": "Learner with access to educational content.",
                "is_staff": False,
            },
            {
                "name": "teacher",
                "display_name": "Teacher",
                "description": "Educator who can upload and manage resources.",
                "is_staff": True,
            },
            {
                "name": "school_admin",
                "display_name": "School Administrator",
                "description": "Manages a school's teachers, students and resources.",
                "is_staff": True,
            },
            {
                "name": "super_admin",
                "display_name": "Super Administrator",
                "description": "Full platform access and configuration.",
                "is_staff": True,
            },
        ]
        for data in defaults:
            if not Role.query.filter_by(name=data["name"]).first():
                role = Role(**data)
                db.session.add(role)
        db.session.commit()


# ── User ──────────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    __tablename__ = "users"
    __table_args__ = (
        db.Index("ix_users_email", "email"),
        db.Index("ix_users_username", "username"),
        db.Index("ix_users_role_id", "role_id"),
    )

    id = db.Column(db.Integer, primary_key=True)

    # Identity
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # Profile
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(20))
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(20))
    profile_picture = db.Column(db.String(255))

    # Student-specific fields
    class_id = db.Column(db.Integer, nullable=True)  # Links to classes.id (Phase 2)
    stream = db.Column(db.String(50))  # science / commerce / arts – for classes 11–12

    # Role and access
    role_id = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    email_verified = db.Column(db.Boolean, default=False, nullable=False)
    email_verification_token = db.Column(db.String(100), unique=True)

    # Language preference
    preferred_language = db.Column(db.String(10), default="en", nullable=False)

    # Password reset
    password_reset_token = db.Column(db.String(100), unique=True)
    password_reset_expires = db.Column(db.DateTime(timezone=True))

    # Login security
    failed_login_attempts = db.Column(db.Integer, default=0, nullable=False)
    locked_until = db.Column(db.DateTime(timezone=True))
    last_login = db.Column(db.DateTime(timezone=True))
    last_login_ip = db.Column(db.String(45))

    # Timestamps
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    role = db.relationship("Role", back_populates="users")
    school_assignments = db.relationship(
        "SchoolAssignment", foreign_keys="[SchoolAssignment.user_id]", back_populates="user", lazy="dynamic"
    )
    audit_logs = db.relationship("AuditLog", back_populates="user", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role.name if self.role else '?'})>"

    # ── Password management ───────────────────────────────────────────────────

    def set_password(self, password: str) -> None:
        """Hash and store password. Never store plain text."""
        self.password_hash = generate_password_hash(password, method="pbkdf2:sha256")

    def check_password(self, password: str) -> bool:
        """Verify a plain-text password against the stored hash."""
        return check_password_hash(self.password_hash, password)

    # ── Flask-Login interface ─────────────────────────────────────────────────

    def get_id(self) -> str:
        return str(self.id)

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    # ── Role helpers ──────────────────────────────────────────────────────────

    def has_role(self, *role_names: str) -> bool:
        return self.role is not None and self.role.name in role_names

    @property
    def is_student(self) -> bool:
        return self.has_role("student")

    @property
    def is_teacher(self) -> bool:
        return self.has_role("teacher")

    @property
    def is_school_admin(self) -> bool:
        return self.has_role("school_admin")

    @property
    def is_super_admin(self) -> bool:
        return self.has_role("super_admin")

    @property
    def is_staff(self) -> bool:
        return self.role is not None and self.role.is_staff

    # ── Display helpers ───────────────────────────────────────────────────────

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def initials(self) -> str:
        parts = [self.first_name[:1], self.last_name[:1]]
        return "".join(p for p in parts if p).upper() or "?"

    @property
    def avatar_url(self) -> str | None:
        if self.profile_picture:
            return f"/storage/profiles/{self.profile_picture}"
        return None

    @property
    def gravatar_url(self) -> str:
        digest = hashlib.md5(self.email.lower().encode()).hexdigest()
        return f"https://www.gravatar.com/avatar/{digest}?d=identicon&s=80"

    # ── Account status ────────────────────────────────────────────────────────

    @property
    def is_locked(self) -> bool:
        if self.locked_until is None:
            return False
        return datetime.now(timezone.utc) < self.locked_until

    def record_failed_login(self, max_attempts: int, lockout_minutes: int) -> None:
        from datetime import timedelta

        self.failed_login_attempts += 1
        if self.failed_login_attempts >= max_attempts:
            self.locked_until = datetime.now(timezone.utc) + timedelta(
                minutes=lockout_minutes
            )

    def reset_failed_logins(self) -> None:
        self.failed_login_attempts = 0
        self.locked_until = None

    def record_login(self, ip_address: str | None = None) -> None:
        self.last_login = datetime.now(timezone.utc)
        self.last_login_ip = ip_address
        self.reset_failed_logins()

    # ── Password reset token ──────────────────────────────────────────────────

    def generate_reset_token(self, expiry_hours: int = 24) -> str:
        from datetime import timedelta

        token = os.urandom(32).hex()
        self.password_reset_token = token
        self.password_reset_expires = datetime.now(timezone.utc) + timedelta(
            hours=expiry_hours
        )
        return token

    def is_reset_token_valid(self, token: str) -> bool:
        if not self.password_reset_token or self.password_reset_expires is None:
            return False
        if self.password_reset_token != token:
            return False
        return datetime.now(timezone.utc) < self.password_reset_expires

    def clear_reset_token(self) -> None:
        self.password_reset_token = None
        self.password_reset_expires = None
