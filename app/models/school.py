"""
VidyaSetu – School models.
Schools are the organizational units that group teachers and students.
School Administrators are assigned to one or more schools.
"""
from __future__ import annotations

from datetime import datetime, timezone

from extensions import db


class School(db.Model):
    __tablename__ = "schools"
    __table_args__ = (
        db.Index("ix_schools_code", "code"),
        db.Index("ix_schools_city", "city"),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    address = db.Column(db.Text)
    city = db.Column(db.String(100))
    district = db.Column(db.String(100))
    state = db.Column(db.String(100), default="Karnataka")
    pincode = db.Column(db.String(10))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(255))
    website = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True, nullable=False)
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
    assignments = db.relationship(
        "SchoolAssignment", back_populates="school", lazy="dynamic"
    )

    def __repr__(self) -> str:
        return f"<School {self.code}: {self.name}>"

    @property
    def active_students(self):
        from app.models.user import User, Role
        student_role = Role.get_by_name("student")
        if not student_role:
            return []
        return (
            User.query.join(SchoolAssignment, User.id == SchoolAssignment.user_id)
            .filter(
                SchoolAssignment.school_id == self.id,
                SchoolAssignment.is_active == True,
                User.role_id == student_role.id,
            )
            .all()
        )


class SchoolAssignment(db.Model):
    """Links a user (student, teacher, school_admin) to a school."""
    __tablename__ = "school_assignments"
    __table_args__ = (
        db.UniqueConstraint("user_id", "school_id", name="uq_user_school"),
        db.Index("ix_school_assignments_school_id", "school_id"),
        db.Index("ix_school_assignments_user_id", "user_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    school_id = db.Column(
        db.Integer, db.ForeignKey("schools.id", ondelete="CASCADE"), nullable=False
    )
    # student / teacher / school_admin
    assignment_type = db.Column(db.String(30), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    assigned_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    assigned_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    user = db.relationship("User", foreign_keys=[user_id], back_populates="school_assignments")
    school = db.relationship("School", back_populates="assignments")

    def __repr__(self) -> str:
        return f"<SchoolAssignment user={self.user_id} school={self.school_id}>"
