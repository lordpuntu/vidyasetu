"""
VidyaSetu – Learning Progress & Activity Models (Phase 3)
Tracks Continue Learning, Reading Progress (PDF page), Video Progress, Module Completion Engine.
"""
from __future__ import annotations
from datetime import datetime, timezone
from extensions import db

class LearningProgress(db.Model):
    __tablename__ = "learning_progress"
    __table_args__ = (
        db.UniqueConstraint("user_id", "subject_id", name="uq_user_subject_progress"),
        db.Index("ix_learning_progress_user_id", "user_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    total_modules = db.Column(db.Integer, default=0)
    completed_modules = db.Column(db.Integer, default=0)
    progress_percentage = db.Column(db.Float, default=0.0)
    last_accessed_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    subject = db.relationship("Subject")


class ModuleCompletion(db.Model):
    __tablename__ = "module_completions"
    __table_args__ = (
        db.UniqueConstraint("user_id", "module_id", name="uq_user_module_completion"),
        db.Index("ix_module_completions_user_id", "user_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    module_id = db.Column(db.Integer, db.ForeignKey("learning_modules.id", ondelete="CASCADE"), nullable=False)
    is_completed = db.Column(db.Boolean, default=False, nullable=False)
    reading_percentage = db.Column(db.Float, default=0.0) # E.g., 100% of pages
    video_watch_percentage = db.Column(db.Float, default=0.0)
    activities_completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    completion_method = db.Column(db.String(50), default="standard_rules") # reading_video_verified

    user = db.relationship("User")
    module = db.relationship("LearningModule", back_populates="completions")


class ReadingProgress(db.Model):
    __tablename__ = "reading_progress"
    __table_args__ = (
        db.UniqueConstraint("user_id", "resource_id", name="uq_user_resource_reading"),
        db.Index("ix_reading_progress_user_id", "user_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey("resources.id", ondelete="CASCADE"), nullable=False)
    current_page = db.Column(db.Integer, default=1)
    total_pages = db.Column(db.Integer, default=1)
    reading_percentage = db.Column(db.Float, default=0.0)
    time_spent_seconds = db.Column(db.Integer, default=0)
    last_read_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    resource = db.relationship("Resource", back_populates="reading_progress")


class VideoProgress(db.Model):
    __tablename__ = "video_progress"
    __table_args__ = (
        db.UniqueConstraint("user_id", "video_id", name="uq_user_video_progress"),
        db.Index("ix_video_progress_user_id", "user_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id", ondelete="CASCADE"), nullable=False)
    playback_position_seconds = db.Column(db.Integer, default=0)
    total_duration_seconds = db.Column(db.Integer, default=0)
    watch_percentage = db.Column(db.Float, default=0.0)
    is_completed = db.Column(db.Boolean, default=False)
    last_watched_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    video = db.relationship("VideoLesson", back_populates="video_progress")


class StudentActivity(db.Model):
    __tablename__ = "student_activity"
    __table_args__ = (
        db.Index("ix_student_activity_user_id", "user_id"),
        db.Index("ix_student_activity_created_at", "created_at"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    activity_type = db.Column(db.String(50), nullable=False) # opened_resource, completed_module, took_quiz, asked_ai
    reference_id = db.Column(db.Integer, nullable=True) # id of the module/resource/quiz
    description = db.Column(db.String(255))
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
