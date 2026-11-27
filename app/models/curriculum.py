"""
VidyaSetu – Curriculum Models (Phase 2)
Classes 1–12 (including I PUC, II PUC, Science, Commerce, Arts/Humanities streams).
"""
from __future__ import annotations
from datetime import datetime, timezone
from extensions import db

class AcademicYear(db.Model):
    __tablename__ = "academic_years"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True) # e.g. "2025-2026"
    title = db.Column(db.String(100), nullable=False)
    is_current = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    syllabus_versions = db.relationship("SyllabusVersion", back_populates="academic_year", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<AcademicYear {self.code}>"


class SyllabusVersion(db.Model):
    __tablename__ = "syllabus_versions"

    id = db.Column(db.Integer, primary_key=True)
    version_name = db.Column(db.String(50), nullable=False) # e.g. "Standard-v2"
    academic_year_id = db.Column(db.Integer, db.ForeignKey("academic_years.id"), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    academic_year = db.relationship("AcademicYear", back_populates="syllabus_versions")
    learning_modules = db.relationship("LearningModule", back_populates="syllabus_version", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<SyllabusVersion {self.version_name}>"


class SchoolClass(db.Model):
    __tablename__ = "classes"

    id = db.Column(db.Integer, primary_key=True)
    class_number = db.Column(db.Integer, unique=True, nullable=False, index=True) # 1 to 12
    name = db.Column(db.String(50), nullable=False) # "Class 1" ... "Class 11 (I PUC)", "Class 12 (II PUC)"
    stage = db.Column(db.String(50), nullable=False) # Primary, Middle, Secondary, Senior Secondary / PUC
    has_streams = db.Column(db.Boolean, default=False, nullable=False) # True for 11 & 12

    subjects = db.relationship("Subject", back_populates="school_class", lazy="dynamic")
    resources = db.relationship("Resource", back_populates="school_class", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<SchoolClass {self.name}>"


class Stream(db.Model):
    __tablename__ = "streams"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(30), unique=True, nullable=False) # science, commerce, arts
    name = db.Column(db.String(100), nullable=False) # Science, Commerce, Arts / Humanities
    description = db.Column(db.Text)

    subjects = db.relationship("Subject", back_populates="stream", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<Stream {self.name}>"


class Subject(db.Model):
    __tablename__ = "subjects"
    __table_args__ = (
        db.UniqueConstraint("code", "class_id", "stream_id", name="uq_subject_class_stream"),
        db.Index("ix_subjects_class_id", "class_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey("classes.id"), nullable=False)
    stream_id = db.Column(db.Integer, db.ForeignKey("streams.id"), nullable=True) # None for classes 1-10
    icon = db.Column(db.String(50), default="book")
    color = db.Column(db.String(20), default="#2563EB")
    display_order = db.Column(db.Integer, default=1)

    school_class = db.relationship("SchoolClass", back_populates="subjects")
    stream = db.relationship("Stream", back_populates="subjects")
    chapters = db.relationship("Chapter", back_populates="subject", lazy="dynamic", cascade="all, delete-orphan")
    resources = db.relationship("Resource", back_populates="subject", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<Subject {self.name} (Class {self.class_id})>"


class Chapter(db.Model):
    __tablename__ = "chapters"
    __table_args__ = (
        db.UniqueConstraint("subject_id", "chapter_number", name="uq_chapter_subject_num"),
        db.Index("ix_chapters_subject_id", "subject_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    chapter_number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    subject = db.relationship("Subject", back_populates="chapters")
    topics = db.relationship("Topic", back_populates="chapter", lazy="dynamic", cascade="all, delete-orphan")
    learning_modules = db.relationship("LearningModule", back_populates="chapter", lazy="dynamic")
    resources = db.relationship("Resource", back_populates="chapter", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<Chapter {self.chapter_number}: {self.title}>"


class Topic(db.Model):
    __tablename__ = "topics"

    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id"), nullable=False)
    topic_number = db.Column(db.Integer, default=1)
    title = db.Column(db.String(255), nullable=False)
    content_text = db.Column(db.Text) # For RAG / AI retrieval
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    chapter = db.relationship("Chapter", back_populates="topics")
    learning_modules = db.relationship("LearningModule", back_populates="topic", lazy="dynamic")
    resources = db.relationship("Resource", back_populates="topic", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<Topic {self.title}>"


class LearningModule(db.Model):
    __tablename__ = "learning_modules"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(100), unique=True, nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id"), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=True)
    syllabus_version_id = db.Column(db.Integer, db.ForeignKey("syllabus_versions.id"), nullable=True)
    summary = db.Column(db.Text)
    learning_objectives = db.Column(db.JSON) # List of objectives
    content_text = db.Column(db.Text) # Official text for RAG and AI Quizzes
    required_reading_pages = db.Column(db.Integer, default=1)
    required_video_minutes = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    chapter = db.relationship("Chapter", back_populates="learning_modules")
    topic = db.relationship("Topic", back_populates="learning_modules")
    syllabus_version = db.relationship("SyllabusVersion", back_populates="learning_modules")
    completions = db.relationship("ModuleCompletion", back_populates="module", lazy="dynamic")
    quizzes = db.relationship("Quiz", back_populates="module", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<LearningModule {self.code}: {self.title}>"
