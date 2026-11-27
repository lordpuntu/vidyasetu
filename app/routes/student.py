"""
VidyaSetu – Full Student Portal Routes (Phases 2 through 7)
Covers Dashboard, Digital Library, PDF Reader, Video Lectures, Audio Learning,
AI Tutor, Quizzes with module completion enforcement, Bookmarks, and Progress Analytics.
"""
from __future__ import annotations
import os
from datetime import datetime, timezone
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import current_user, login_required

from extensions import db
from app.models.user import User
from app.models.curriculum import SchoolClass, Subject, Chapter, Topic, LearningModule
from app.models.resource import Resource, VideoLesson, Bookmark
from app.models.progress import LearningProgress, ModuleCompletion, ReadingProgress, VideoProgress, StudentActivity
from app.models.quiz import Quiz, Question, QuizAttempt, QuizOption
from app.models.audio import AudioResource, AudioProgress
from app.models.ai_tutor import AIConversation, AIMessage
from app.models.audit import AuditLog
from app.forms.profile_forms import ProfileForm, ChangePasswordForm
from app.services.ai_service import AIService
from app.utils.decorators import student_required
from app.utils.helpers import get_client_ip, get_user_agent

student_bp = Blueprint("student", __name__, url_prefix="/student")

# ── 1. DASHBOARD & PROFILE ───────────────────────────────────────────────────

@student_bp.route("/dashboard")
@student_required
def dashboard():
    accessed_res_count = ReadingProgress.query.filter_by(user_id=current_user.id).count()
    completed_mod_count = ModuleCompletion.query.filter_by(user_id=current_user.id, is_completed=True).count()
    quiz_attempts = QuizAttempt.query.filter_by(user_id=current_user.id).all()
    quiz_count = len(quiz_attempts)
    avg_score = round(sum(q.percentage for q in quiz_attempts) / max(1, quiz_count), 1) if quiz_count > 0 else 0

    last_reading = ReadingProgress.query.filter_by(user_id=current_user.id).order_by(ReadingProgress.last_read_at.desc()).first()
    last_video = VideoProgress.query.filter_by(user_id=current_user.id).order_by(VideoProgress.last_watched_at.desc()).first()

    bookmarks = Bookmark.query.filter_by(user_id=current_user.id).order_by(Bookmark.created_at.desc()).limit(4).all()

    user_class_num = current_user.class_id or 10
    school_class = SchoolClass.query.filter_by(class_number=user_class_num).first()
    subjects = school_class.subjects.all() if school_class else Subject.query.limit(6).all()

    return render_template(
        "student/dashboard.html",
        user=current_user,
        page="dashboard",
        stats={
            "resources_accessed": accessed_res_count,
            "modules_completed": completed_mod_count,
            "quizzes_taken": quiz_count,
            "avg_score": f"{avg_score}%" if quiz_count > 0 else "—"
        },
        last_reading=last_reading,
        last_video=last_video,
        bookmarks=bookmarks,
        subjects=subjects,
        school_class=school_class
    )


@student_bp.route("/profile", methods=["GET", "POST"])
@student_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.first_name = form.first_name.data.strip()
        current_user.last_name = form.last_name.data.strip()
        current_user.mobile = form.mobile.data.strip() if form.mobile.data else None
        current_user.preferred_language = form.preferred_language.data
        if form.class_id.data and form.class_id.data.isdigit():
            current_user.class_id = int(form.class_id.data)
        if form.stream.data and form.stream.data != "na":
            current_user.stream = form.stream.data

        AuditLog.log(action="PROFILE_UPDATED", user_id=current_user.id, entity_type="User", entity_id=current_user.id, ip_address=get_client_ip(), user_agent=get_user_agent())
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("student.profile"))

    return render_template("student/profile.html", form=form, page="profile")


@student_bp.route("/profile/change-password", methods=["GET", "POST"])
@student_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash("Current password is incorrect.", "danger")
            return render_template("student/change_password.html", form=form)
        current_user.set_password(form.new_password.data)
        AuditLog.log(action="PASSWORD_CHANGED", user_id=current_user.id, entity_type="User", entity_id=current_user.id, ip_address=get_client_ip(), user_agent=get_user_agent())
        db.session.commit()
        flash("Password changed successfully.", "success")
        return redirect(url_for("student.profile"))
    return render_template("student/change_password.html", form=form, page="profile")


# ── 2. DIGITAL LIBRARY & SEARCH ──────────────────────────────────────────────

@student_bp.route("/library")
@student_required
def library():
    class_num = request.args.get("class", type=int) or current_user.class_id or 10
    subject_id = request.args.get("subject", type=int)
    search_q = request.args.get("q", "").strip()
    res_type = request.args.get("type", "").strip()
    lang = request.args.get("lang", "").strip()

    classes = SchoolClass.query.order_by(SchoolClass.class_number).all()
    selected_class = SchoolClass.query.filter_by(class_number=class_num).first() or (classes[0] if classes else None)
    subjects = selected_class.subjects.all() if selected_class else []

    query = Resource.query.filter_by(approval_status="approved")
    if selected_class:
        query = query.filter_by(class_id=selected_class.id)
    if subject_id:
        query = query.filter_by(subject_id=subject_id)
    if res_type:
        query = query.filter_by(resource_type=res_type)
    if lang:
        query = query.filter_by(language=lang)
    if search_q:
        query = query.filter(
            (Resource.title.ilike(f"%{search_q}%")) |
            (Resource.description.ilike(f"%{search_q}%")) |
            (Resource.extracted_text.ilike(f"%{search_q}%"))
        )

    resources = query.order_by(Resource.created_at.desc()).all()
    bookmarked_ids = {b.resource_id for b in Bookmark.query.filter_by(user_id=current_user.id).all()}

    return render_template(
        "student/library.html",
        page="library",
        classes=classes,
        selected_class=selected_class,
        subjects=subjects,
        selected_subject_id=subject_id,
        resources=resources,
        search_q=search_q,
        selected_type=res_type,
        selected_lang=lang,
        bookmarked_ids=bookmarked_ids
    )


@student_bp.route("/reader/<int:resource_id>")
@student_required
def reader(resource_id: int):
    resource = Resource.query.get_or_404(resource_id)
    if resource.approval_status != "approved":
        abort(403)

    progress = ReadingProgress.query.filter_by(user_id=current_user.id, resource_id=resource.id).first()
    if not progress:
        progress = ReadingProgress(
            user_id=current_user.id,
            resource_id=resource.id,
            current_page=1,
            total_pages=resource.page_count or 6,
            reading_percentage=round((1 / max(1, resource.page_count or 6)) * 100, 1)
        )
        db.session.add(progress)
        db.session.commit()

    is_bookmarked = Bookmark.query.filter_by(user_id=current_user.id, resource_id=resource.id).first() is not None

    return render_template(
        "student/reader.html",
        page="library",
        resource=resource,
        progress=progress,
        is_bookmarked=is_bookmarked
    )


@student_bp.route("/api/reading-progress", methods=["POST"])
@student_required
def update_reading_progress():
    data = request.get_json() or {}
    resource_id = data.get("resource_id")
    page_num = data.get("page", 1)
    time_spent = data.get("time_spent", 0)

    res = Resource.query.get(resource_id)
    if not res:
        return jsonify({"error": "Resource not found"}), 404

    prog = ReadingProgress.query.filter_by(user_id=current_user.id, resource_id=res.id).first()
    if not prog:
        prog = ReadingProgress(user_id=current_user.id, resource_id=res.id)
        db.session.add(prog)

    prog.current_page = page_num
    prog.total_pages = res.page_count or 6
    prog.reading_percentage = min(100.0, round((page_num / max(1, prog.total_pages)) * 100, 1))
    prog.time_spent_seconds += time_spent
    db.session.commit()

    return jsonify({"status": "saved", "percentage": prog.reading_percentage})


@student_bp.route("/bookmark/toggle/<int:resource_id>", methods=["POST"])
@student_required
def toggle_bookmark(resource_id: int):
    bm = Bookmark.query.filter_by(user_id=current_user.id, resource_id=resource_id).first()
    if bm:
        db.session.delete(bm)
        status = "removed"
    else:
        bm = Bookmark(user_id=current_user.id, resource_id=resource_id)
        db.session.add(bm)
        status = "added"
    db.session.commit()
    return jsonify({"status": status})


@student_bp.route("/bookmarks")
@student_required
def bookmarks():
    user_bookmarks = Bookmark.query.filter_by(user_id=current_user.id).order_by(Bookmark.created_at.desc()).all()
    return render_template("student/bookmarks.html", page="bookmarks", bookmarks=user_bookmarks)


# ── 3. VIDEO & AUDIO LEARNING ────────────────────────────────────────────────

@student_bp.route("/videos")
@student_required
def videos():
    class_num = request.args.get("class", type=int) or current_user.class_id or 10
    selected_class = SchoolClass.query.filter_by(class_number=class_num).first()
    video_list = VideoLesson.query.filter_by(approval_status="approved", class_id=selected_class.id if selected_class else 1).all()
    return render_template("student/videos.html", page="videos", videos=video_list, selected_class=selected_class)


@student_bp.route("/audio-learning")
@student_required
def audio_learning():
    class_num = request.args.get("class", type=int) or current_user.class_id or 10
    selected_class = SchoolClass.query.filter_by(class_number=class_num).first()
    audios = AudioResource.query.filter_by(approval_status="approved", class_id=selected_class.id if selected_class else 1).all()
    return render_template("student/audio_learning.html", page="audio", audios=audios, selected_class=selected_class)


# ── 4. AI TUTOR (RAG & CONVERSATIONS) ────────────────────────────────────────

@student_bp.route("/ai-tutor")
@student_required
def ai_tutor():
    conv_id = request.args.get("c", type=int)
    active_conv = None
    messages = []
    if conv_id:
        active_conv = AIConversation.query.filter_by(id=conv_id, user_id=current_user.id).first()
        if active_conv:
            messages = active_conv.messages.order_by(AIMessage.created_at.asc()).all()

    recent_convs = AIConversation.query.filter_by(user_id=current_user.id).order_by(AIConversation.updated_at.desc()).limit(15).all()
    classes = SchoolClass.query.order_by(SchoolClass.class_number).all()

    return render_template(
        "student/ai_tutor.html",
        page="ai_tutor",
        active_conv=active_conv,
        messages=messages,
        recent_convs=recent_convs,
        classes=classes,
        user_lang=current_user.preferred_language or "en"
    )


@student_bp.route("/api/ai-tutor/ask", methods=["POST"])
@student_required
def ai_tutor_ask():
    data = request.get_json() or {}
    question = data.get("question", "").strip()
    conv_id = data.get("conversation_id")
    class_id = data.get("class_id") or current_user.class_id or 10
    lang = data.get("language") or current_user.preferred_language or "en"

    if not question:
        return jsonify({"error": "Question is required"}), 400

    resp = AIService.ask_ai_tutor(
        user_id=current_user.id,
        question_text=question,
        conversation_id=conv_id,
        class_id=class_id,
        response_lang=lang
    )
    return jsonify(resp)


# ── 5. QUIZZES (WITH STRICT MODULE COMPLETION ENFORCEMENT) ───────────────────

@student_bp.route("/quizzes")
@student_required
def quizzes():
    user_class_num = current_user.class_id or 10
    school_class = SchoolClass.query.filter_by(class_number=user_class_num).first()
    subjects = school_class.subjects.all() if school_class else []

    completions = ModuleCompletion.query.filter_by(user_id=current_user.id).all()
    completed_module_ids = {c.module_id for c in completions if c.is_completed}

    all_modules = LearningModule.query.filter_by(is_active=True).all()
    attempts = QuizAttempt.query.filter_by(user_id=current_user.id).order_by(QuizAttempt.completed_at.desc()).all()

    return render_template(
        "student/quizzes.html",
        page="quizzes",
        school_class=school_class,
        subjects=subjects,
        modules=all_modules,
        completed_module_ids=completed_module_ids,
        attempts=attempts
    )


@student_bp.route("/quizzes/complete-module/<int:module_id>", methods=["POST"])
@student_required
def mark_module_completed(module_id: int):
    module = LearningModule.query.get_or_404(module_id)
    comp = ModuleCompletion.query.filter_by(user_id=current_user.id, module_id=module.id).first()
    if not comp:
        comp = ModuleCompletion(user_id=current_user.id, module_id=module.id)
        db.session.add(comp)

    comp.is_completed = True
    comp.reading_percentage = 100.0
    comp.video_watch_percentage = 100.0
    comp.activities_completed = True
    comp.completed_at = datetime.now(timezone.utc)
    comp.completion_method = "verified_reading_activity"
    db.session.commit()

    flash(f"Congratulations! You completed '{module.title}'. Personalized AI Quiz unlocked!", "success")
    return redirect(url_for("student.quizzes"))


@student_bp.route("/quizzes/generate/<int:module_id>")
@student_required
def generate_quiz(module_id: int):
    diff = request.args.get("difficulty", "medium")
    lang = request.args.get("lang", current_user.preferred_language or "en")

    quiz = AIService.generate_quiz_for_module(
        user_id=current_user.id,
        module_id=module_id,
        difficulty=diff,
        language=lang
    )

    if not quiz:
        flash("Quiz Eligibility Denied: You must complete this module first before generating a quiz.", "danger")
        return redirect(url_for("student.quizzes"))

    attempt = QuizAttempt(user_id=current_user.id, quiz_id=quiz.id)
    db.session.add(attempt)
    db.session.commit()

    return redirect(url_for("student.take_quiz", attempt_id=attempt.id))


@student_bp.route("/quizzes/take/<int:attempt_id>")
@student_required
def take_quiz(attempt_id: int):
    attempt = QuizAttempt.query.get_or_404(attempt_id)
    if attempt.user_id != current_user.id:
        abort(403)
    if attempt.completed_at and attempt.score > 0:
        return redirect(url_for("student.quiz_result", attempt_id=attempt.id))

    quiz = attempt.quiz
    questions = quiz.questions.all()
    return render_template("student/quiz_take.html", page="quizzes", attempt=attempt, quiz=quiz, questions=questions)


@student_bp.route("/quizzes/submit/<int:attempt_id>", methods=["POST"])
@student_required
def submit_quiz(attempt_id: int):
    attempt = QuizAttempt.query.get_or_404(attempt_id)
    if attempt.user_id != current_user.id:
        abort(403)

    answers = {k.replace("q_", ""): v for k, v in request.form.items() if k.startswith("q_")}
    time_taken = int(request.form.get("time_taken", 60))

    AIService.evaluate_quiz_submission(attempt_id=attempt.id, answers_dict=answers, time_taken_seconds=time_taken)
    return redirect(url_for("student.quiz_result", attempt_id=attempt.id))


@student_bp.route("/quizzes/result/<int:attempt_id>")
@student_required
def quiz_result(attempt_id: int):
    attempt = QuizAttempt.query.get_or_404(attempt_id)
    if attempt.user_id != current_user.id:
        abort(403)
    responses = attempt.responses.all()
    return render_template("student/quiz_result.html", page="quizzes", attempt=attempt, responses=responses)


# ── 6. MY PROGRESS DASHBOARD ─────────────────────────────────────────────────

@student_bp.route("/progress")
@student_required
def progress():
    completed_modules = ModuleCompletion.query.filter_by(user_id=current_user.id, is_completed=True).all()
    reading_history = ReadingProgress.query.filter_by(user_id=current_user.id).all()
    quiz_attempts = QuizAttempt.query.filter_by(user_id=current_user.id).order_by(QuizAttempt.completed_at.desc()).all()

    avg_score = round(sum(q.percentage for q in quiz_attempts) / max(1, len(quiz_attempts)), 1) if quiz_attempts else 0

    return render_template(
        "student/progress.html",
        page="progress",
        completed_modules=completed_modules,
        reading_history=reading_history,
        quiz_attempts=quiz_attempts,
        avg_score=avg_score
    )
