"""
VidyaSetu – Audio & Voice Learning Models (Phase 7)
Supports Text-to-Speech (TTS), Speech-to-Text (STT), Audio Lessons, and Voice AI Tutor.
"""
from __future__ import annotations
from datetime import datetime, timezone
from extensions import db

class AudioResource(db.Model):
    __tablename__ = "audio_resources"
    __table_args__ = (
        db.Index("ix_audio_class_subject", "class_id", "subject_id"),
        db.Index("ix_audio_approval_status", "approval_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    audio_file_path = db.Column(db.String(500), nullable=False)
    duration_seconds = db.Column(db.Integer, default=0)
    language = db.Column(db.String(10), default="en", nullable=False) # en, kn, hi, te, ta
    thumbnail_path = db.Column(db.String(500), nullable=True)

    class_id = db.Column(db.Integer, db.ForeignKey("classes.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id"), nullable=True)

    contributor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    approval_status = db.Column(db.String(30), default="approved", nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    plays_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    contributor = db.relationship("User", foreign_keys=[contributor_id])
    progress = db.relationship("AudioProgress", back_populates="audio_resource", lazy="dynamic", cascade="all, delete-orphan")


class AudioProgress(db.Model):
    __tablename__ = "audio_progress"
    __table_args__ = (
        db.UniqueConstraint("user_id", "audio_resource_id", name="uq_user_audio_progress"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    audio_resource_id = db.Column(db.Integer, db.ForeignKey("audio_resources.id", ondelete="CASCADE"), nullable=False)
    playback_position_seconds = db.Column(db.Integer, default=0)
    duration_seconds = db.Column(db.Integer, default=0)
    listening_percentage = db.Column(db.Float, default=0.0)
    last_listened_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    audio_resource = db.relationship("AudioResource", back_populates="progress")


class SpeechGenerationHistory(db.Model):
    __tablename__ = "speech_generation_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    text_content = db.Column(db.Text, nullable=False)
    language = db.Column(db.String(10), default="en", nullable=False)
    provider = db.Column(db.String(50), default="google_tts")
    audio_path = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
