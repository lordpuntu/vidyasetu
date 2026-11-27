"""
VidyaSetu – AI Tutor & Retrieval Augmented Generation (RAG) Models (Phase 5)
Provides conversation tracking, user isolation, and source context linking.
"""
from __future__ import annotations
from datetime import datetime, timezone
from extensions import db

class AIConversation(db.Model):
    __tablename__ = "ai_conversations"
    __table_args__ = (
        db.Index("ix_ai_conversations_user_id", "user_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(255), default="New Learning Session")
    class_id = db.Column(db.Integer, db.ForeignKey("classes.id"), nullable=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id"), nullable=True)
    response_language = db.Column(db.String(10), default="en", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    school_class = db.relationship("SchoolClass")
    subject = db.relationship("Subject")
    chapter = db.relationship("Chapter")
    messages = db.relationship("AIMessage", back_populates="conversation", lazy="dynamic", cascade="all, delete-orphan")


class AIMessage(db.Model):
    __tablename__ = "ai_messages"

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey("ai_conversations.id", ondelete="CASCADE"), nullable=False)
    sender = db.Column(db.String(20), nullable=False) # "student" or "tutor"
    content = db.Column(db.Text, nullable=False)
    language = db.Column(db.String(10), default="en")
    is_voice = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    conversation = db.relationship("AIConversation", back_populates="messages")
    retrieval_sources = db.relationship("RetrievalSource", back_populates="message", lazy="dynamic", cascade="all, delete-orphan")


class RetrievalSource(db.Model):
    __tablename__ = "retrieval_sources"

    id = db.Column(db.Integer, primary_key=True)
    message_id = db.Column(db.Integer, db.ForeignKey("ai_messages.id", ondelete="CASCADE"), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey("resources.id", ondelete="SET NULL"), nullable=True)
    module_id = db.Column(db.Integer, db.ForeignKey("learning_modules.id", ondelete="SET NULL"), nullable=True)
    source_title = db.Column(db.String(255), nullable=False)
    page_number = db.Column(db.Integer, nullable=True)
    excerpt = db.Column(db.Text, nullable=True)
    relevance_score = db.Column(db.Float, default=1.0)

    message = db.relationship("AIMessage", back_populates="retrieval_sources")
    resource = db.relationship("Resource")
    module = db.relationship("LearningModule")
