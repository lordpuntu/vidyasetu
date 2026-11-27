"""
VidyaSetu – Resource, Video & Library Models (Phase 2)
Supports textbooks, notes, worksheets, model papers, video lessons, and bookmarks.
"""
from __future__ import annotations
from datetime import datetime, timezone
from extensions import db

class Resource(db.Model):
    __tablename__ = "resources"
    __table_args__ = (
        db.Index("ix_resources_class_subject", "class_id", "subject_id"),
        db.Index("ix_resources_approval_status", "approval_status"),
        db.Index("ix_resources_resource_type", "resource_type"),
        db.Index("ix_resources_language", "language"),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    resource_type = db.Column(db.String(50), nullable=False) # textbook, notes, worksheet, previous_paper, model_paper, reference
    file_path = db.Column(db.String(500), nullable=True) # relative path in storage/
    file_size = db.Column(db.Integer, default=0) # bytes
    mime_type = db.Column(db.String(100), default="application/pdf")
    page_count = db.Column(db.Integer, default=1)
    thumbnail_path = db.Column(db.String(500), nullable=True)

    # Curriculum Links
    class_id = db.Column(db.Integer, db.ForeignKey("classes.id"), nullable=False)
    stream_id = db.Column(db.Integer, db.ForeignKey("streams.id"), nullable=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id"), nullable=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=True)

    # Metadata & Multilingual
    language = db.Column(db.String(10), default="en", nullable=False) # en, kn, hi, te, ta
    is_original = db.Column(db.Boolean, default=True, nullable=False)
    academic_year = db.Column(db.String(20), default="2025-2026")

    # Workflow & Community Approval
    contributor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    approval_status = db.Column(db.String(30), default="pending", nullable=False) # pending, approved, rejected
    reviewer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    rejection_reason = db.Column(db.Text, nullable=True)
    reviewed_at = db.Column(db.DateTime(timezone=True), nullable=True)

    extracted_text = db.Column(db.Text, nullable=True) # Extracted via PyMuPDF for RAG search
    download_allowed = db.Column(db.Boolean, default=True, nullable=False)
    views_count = db.Column(db.Integer, default=0)

    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    school_class = db.relationship("SchoolClass", back_populates="resources")
    stream = db.relationship("Stream")
    subject = db.relationship("Subject", back_populates="resources")
    chapter = db.relationship("Chapter", back_populates="resources")
    topic = db.relationship("Topic", back_populates="resources")
    contributor = db.relationship("User", foreign_keys=[contributor_id])
    reviewer = db.relationship("User", foreign_keys=[reviewer_id])
    bookmarks = db.relationship("Bookmark", back_populates="resource", lazy="dynamic", cascade="all, delete-orphan")
    reading_progress = db.relationship("ReadingProgress", back_populates="resource", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Resource {self.title} ({self.resource_type})>"


class VideoLesson(db.Model):
    __tablename__ = "videos"
    __table_args__ = (
        db.Index("ix_videos_class_subject", "class_id", "subject_id"),
        db.Index("ix_videos_approval_status", "approval_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    video_url = db.Column(db.String(500), nullable=True) # Direct URL / Embed / Storage file
    duration_seconds = db.Column(db.Integer, default=0)
    thumbnail_url = db.Column(db.String(500), nullable=True)
    language = db.Column(db.String(10), default="en", nullable=False)

    class_id = db.Column(db.Integer, db.ForeignKey("classes.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id"), nullable=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=True)

    contributor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    approval_status = db.Column(db.String(30), default="approved", nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    views_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    contributor = db.relationship("User", foreign_keys=[contributor_id])
    video_progress = db.relationship("VideoProgress", back_populates="video", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<VideoLesson {self.title}>"


class Bookmark(db.Model):
    __tablename__ = "bookmarks"
    __table_args__ = (
        db.UniqueConstraint("user_id", "resource_id", name="uq_user_resource_bookmark"),
        db.Index("ix_bookmarks_user_id", "user_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey("resources.id", ondelete="CASCADE"), nullable=False)
    notes = db.Column(db.String(255))
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    resource = db.relationship("Resource", back_populates="bookmarks")

    def __repr__(self) -> str:
        return f"<Bookmark user={self.user_id} resource={self.resource_id}>"
