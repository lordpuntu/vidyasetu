"""
VidyaSetu – Unified Staff & Community Portal Routes (Phase 8)
Supports Teachers, School Administrators, and Super Administrators.
Features:
- Teacher: Upload educational resources, video/audio links, manage submissions
- School Admin: Approve/Reject community submissions, manage school students/teachers, view school analytics
- Super Admin: Full platform governance, all schools/users, curriculum management, audit logs
"""
from __future__ import annotations
import os
from datetime import datetime, timezone
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, current_app
from flask_login import current_user
from werkzeug.utils import secure_filename

from extensions import db
from app.models.user import User, Role
from app.models.school import School, SchoolAssignment
from app.models.curriculum import SchoolClass, Subject, Chapter, Topic, LearningModule, AcademicYear
from app.models.resource import Resource, VideoLesson
from app.models.audio import AudioResource
from app.models.quiz import Quiz
from app.models.audit import AuditLog
from app.utils.decorators import staff_required, school_admin_required, super_admin_required
from app.utils.helpers import get_client_ip, get_user_agent

staff_bp = Blueprint("staff", __name__, url_prefix="/staff")

@staff_bp.route("/dashboard")
@staff_required
def dashboard():
    stats = {
        "pending_resources": Resource.query.filter_by(approval_status="pending").count(),
        "approved_resources": Resource.query.filter_by(approval_status="approved").count(),
        "total_videos": VideoLesson.query.count(),
        "total_audios": AudioResource.query.count()
    }
    if current_user.is_super_admin:
        stats["total_users"] = User.query.filter_by(is_active=True).count()
        stats["total_schools"] = School.query.filter_by(is_active=True).count()
        student_role = Role.get_by_name("student")
        teacher_role = Role.get_by_name("teacher")
        stats["total_students"] = User.query.filter_by(role_id=student_role.id).count() if student_role else 0
        stats["total_teachers"] = User.query.filter_by(role_id=teacher_role.id).count() if teacher_role else 0
    elif current_user.is_school_admin:
        assignments = current_user.school_assignments.filter_by(is_active=True).all()
        stats["assigned_schools"] = len(assignments)

    recent_resources = Resource.query.order_by(Resource.created_at.desc()).limit(6).all()
    return render_template("staff/dashboard.html", user=current_user, stats=stats, recent_resources=recent_resources, page="dashboard")


@staff_bp.route("/profile")
@staff_required
def profile():
    return render_template("staff/profile.html", user=current_user, page="profile")


# ── RESOURCE MANAGEMENT & APPROVAL WORKFLOW ──────────────────────────────────

@staff_bp.route("/resources")
@staff_required
def resources():
    status = request.args.get("status", "all")
    q = Resource.query
    if not current_user.has_role("school_admin", "super_admin"):
        q = q.filter((Resource.contributor_id == current_user.id) | (Resource.approval_status == "approved"))

    if status != "all":
        q = q.filter_by(approval_status=status)

    res_list = q.order_by(Resource.created_at.desc()).all()
    return render_template("staff/resources.html", resources=res_list, filter_status=status, page="resources")


@staff_bp.route("/resources/upload", methods=["GET", "POST"])
@staff_required
def upload_resource():
    classes = SchoolClass.query.order_by(SchoolClass.class_number).all()
    subjects = Subject.query.order_by(Subject.name).all()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        res_type = request.form.get("resource_type", "notes")
        class_id = request.form.get("class_id", type=int)
        subject_id = request.form.get("subject_id", type=int)
        language = request.form.get("language", "en")
        content_text = request.form.get("content_text", "").strip()

        if not title or not class_id or not subject_id:
            flash("Please fill in all mandatory fields.", "danger")
            return render_template("staff/upload_resource.html", classes=classes, subjects=subjects, page="resources")

        file = request.files.get("file")
        file_path = None
        if file and file.filename:
            fname = secure_filename(file.filename)
            upload_dir = os.path.join(current_app.config.get("STORAGE_PATH", "storage"), "ebooks")
            os.makedirs(upload_dir, exist_ok=True)
            saved_name = f"{int(datetime.now().timestamp())}_{fname}"
            file.save(os.path.join(upload_dir, saved_name))
            file_path = f"ebooks/{saved_name}"

        status = "approved" if current_user.has_role("school_admin", "super_admin") else "pending"

        res = Resource(
            title=title,
            description=description,
            resource_type=res_type,
            file_path=file_path,
            page_count=6,
            class_id=class_id,
            subject_id=subject_id,
            language=language,
            extracted_text=content_text or description,
            contributor_id=current_user.id,
            approval_status=status,
            download_allowed=True
        )
        db.session.add(res)
        AuditLog.log(action="RESOURCE_UPLOADED", user_id=current_user.id, entity_type="Resource", new_values={"title": title, "status": status}, ip_address=get_client_ip(), user_agent=get_user_agent())
        db.session.commit()

        flash(f"Resource '{title}' uploaded successfully! Status: {status.capitalize()}", "success")
        return redirect(url_for("staff.resources"))

    return render_template("staff/upload_resource.html", classes=classes, subjects=subjects, page="resources")


@staff_bp.route("/resources/review/<int:resource_id>/<action>", methods=["POST"])
@school_admin_required
def review_resource(resource_id: int, action: str):
    res = Resource.query.get_or_404(resource_id)
    if action == "approve":
        res.approval_status = "approved"
        res.reviewer_id = current_user.id
        res.reviewed_at = datetime.now(timezone.utc)
        AuditLog.log(action="RESOURCE_APPROVED", user_id=current_user.id, entity_type="Resource", entity_id=res.id, ip_address=get_client_ip(), user_agent=get_user_agent())
        flash(f"Resource '{res.title}' has been approved and published to the Student Library.", "success")
    elif action == "reject":
        reason = request.form.get("reason", "Content does not meet accuracy guidelines.")
        res.approval_status = "rejected"
        res.rejection_reason = reason
        res.reviewer_id = current_user.id
        res.reviewed_at = datetime.now(timezone.utc)
        AuditLog.log(action="RESOURCE_REJECTED", user_id=current_user.id, entity_type="Resource", entity_id=res.id, new_values={"reason": reason}, ip_address=get_client_ip(), user_agent=get_user_agent())
        flash(f"Resource '{res.title}' was rejected.", "warning")
    db.session.commit()
    return redirect(url_for("staff.resources"))


# ── SCHOOLS, USERS, & CURRICULUM MANAGEMENT ──────────────────────────────────

@staff_bp.route("/schools", methods=["GET", "POST"])
@school_admin_required
def schools():
    if request.method == "POST" and current_user.is_super_admin:
        name = request.form.get("name", "").strip()
        code = request.form.get("code", "").strip()
        city = request.form.get("city", "").strip()
        if name and code:
            s = School(name=name, code=code, city=city, state="Karnataka", is_active=True)
            db.session.add(s)
            db.session.commit()
            flash(f"School '{name}' created successfully.", "success")
            return redirect(url_for("staff.schools"))

    all_schools = School.query.all() if current_user.is_super_admin else [a.school for a in current_user.school_assignments.all()]
    return render_template("staff/schools.html", schools=all_schools, page="schools")


@staff_bp.route("/users")
@super_admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("staff/users.html", users=all_users, page="users")


@staff_bp.route("/audit-logs")
@super_admin_required
def audit_logs():
    logs = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(200).all()
    return render_template("staff/audit_logs.html", logs=logs, page="audit_logs")


@staff_bp.route("/curriculum")
@school_admin_required
def curriculum():
    classes = SchoolClass.query.order_by(SchoolClass.class_number).all()
    modules = LearningModule.query.order_by(LearningModule.created_at.desc()).all()
    return render_template("staff/curriculum.html", classes=classes, modules=modules, page="curriculum")


@staff_bp.route("/analytics")
@school_admin_required
def analytics():
    total_completions = db.session.query(db.func.count(LearningModule.id)).scalar()
    total_resources = Resource.query.count()
    total_quizzes = Quiz.query.count()
    return render_template("staff/analytics.html", total_completions=total_completions, total_resources=total_resources, total_quizzes=total_quizzes, page="analytics")


@staff_bp.route("/translations")
@staff_required
def translations():
    return render_template("staff/translations.html", page="translations")
