"""
VidyaSetu – Multilingual & Translation Models (Phase 4)
Supports 5 Languages: English (en), Kannada (kn), Hindi (hi), Telugu (te), Tamil (ta).
"""
from __future__ import annotations
from datetime import datetime, timezone
from extensions import db

class Language(db.Model):
    __tablename__ = "languages"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), unique=True, nullable=False) # en, kn, hi, te, ta
    name = db.Column(db.String(50), nullable=False) # English, Kannada, Hindi, Telugu, Tamil
    native_name = db.Column(db.String(100), nullable=False) # English, ಕನ್ನಡ, हिन्दी, తెలుగు, தமிழ்
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    tts_voice_code = db.Column(db.String(50)) # For Google TTS / localized TTS

    def __repr__(self) -> str:
        return f"<Language {self.code} - {self.native_name}>"


class UserPreference(db.Model):
    __tablename__ = "user_preferences"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    ui_language = db.Column(db.String(10), default="en", nullable=False)
    content_language = db.Column(db.String(10), default="en", nullable=False)
    speech_voice_speed = db.Column(db.Float, default=1.0)
    audio_auto_play = db.Column(db.Boolean, default=False)

    user = db.relationship("User")


class ResourceTranslation(db.Model):
    __tablename__ = "resource_translations"
    __table_args__ = (
        db.UniqueConstraint("resource_id", "target_language", name="uq_resource_trans_lang"),
    )

    id = db.Column(db.Integer, primary_key=True)
    resource_id = db.Column(db.Integer, db.ForeignKey("resources.id", ondelete="CASCADE"), nullable=False)
    target_language = db.Column(db.String(10), nullable=False)
    translated_title = db.Column(db.String(255), nullable=False)
    translated_description = db.Column(db.Text)
    translated_file_path = db.Column(db.String(500), nullable=True)
    approval_status = db.Column(db.String(30), default="pending", nullable=False) # pending, approved, rejected
    reviewer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    resource = db.relationship("Resource")


class ModuleTranslation(db.Model):
    __tablename__ = "module_translations"
    __table_args__ = (
        db.UniqueConstraint("module_id", "target_language", name="uq_module_trans_lang"),
    )

    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey("learning_modules.id", ondelete="CASCADE"), nullable=False)
    target_language = db.Column(db.String(10), nullable=False)
    translated_title = db.Column(db.String(255), nullable=False)
    translated_summary = db.Column(db.Text)
    translated_content = db.Column(db.Text)
    approval_status = db.Column(db.String(30), default="approved", nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    module = db.relationship("LearningModule")


class TranslationHistory(db.Model):
    __tablename__ = "translation_history"

    id = db.Column(db.Integer, primary_key=True)
    source_language = db.Column(db.String(10), nullable=False)
    target_language = db.Column(db.String(10), nullable=False)
    entity_type = db.Column(db.String(50), nullable=False) # Resource, Module
    entity_id = db.Column(db.Integer, nullable=False)
    provider = db.Column(db.String(50), default="internal_reviewer")
    status = db.Column(db.String(30), default="completed")
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
