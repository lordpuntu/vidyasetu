"""
VidyaSetu – AI Quiz Generation & Evaluation Models (Phase 6)
Ensures quiz generation happens ONLY after module completion.
Supports MCQ, True/False, and Fill-in-the-Blank with answer key validation and performance analysis.
"""
from __future__ import annotations
from datetime import datetime, timezone
from extensions import db

class Quiz(db.Model):
    __tablename__ = "quizzes"
    __table_args__ = (
        db.Index("ix_quizzes_module_id", "module_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    module_id = db.Column(db.Integer, db.ForeignKey("learning_modules.id", ondelete="CASCADE"), nullable=False)
    difficulty = db.Column(db.String(20), default="medium", nullable=False) # easy, medium, difficult
    language = db.Column(db.String(10), default="en", nullable=False)
    total_marks = db.Column(db.Integer, default=10)
    time_limit_minutes = db.Column(db.Integer, default=15)
    is_ai_generated = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    module = db.relationship("LearningModule", back_populates="quizzes")
    questions = db.relationship("Question", back_populates="quiz", lazy="dynamic", cascade="all, delete-orphan")
    attempts = db.relationship("QuizAttempt", back_populates="quiz", lazy="dynamic", cascade="all, delete-orphan")


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False)
    question_type = db.Column(db.String(30), default="mcq", nullable=False) # mcq, true_false, fill_blank
    prompt = db.Column(db.Text, nullable=False)
    explanation = db.Column(db.Text, nullable=False) # Explains the correct answer
    correct_answer_text = db.Column(db.String(255), nullable=True) # For fill_blank & validation
    marks = db.Column(db.Integer, default=1)
    validation_status = db.Column(db.String(30), default="verified") # verified, withheld

    quiz = db.relationship("Quiz", back_populates="questions")
    options = db.relationship("QuizOption", back_populates="question", lazy="dynamic", cascade="all, delete-orphan")
    responses = db.relationship("QuizResponse", back_populates="question", lazy="dynamic")


class QuizOption(db.Model):
    __tablename__ = "quiz_options"

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    option_key = db.Column(db.String(5), nullable=False) # A, B, C, D or TRUE, FALSE
    option_text = db.Column(db.Text, nullable=False)
    is_correct = db.Column(db.Boolean, default=False, nullable=False)

    question = db.relationship("Question", back_populates="options")


class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"
    __table_args__ = (
        db.Index("ix_quiz_attempts_user_id", "user_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id", ondelete="CASCADE"), nullable=False)
    score = db.Column(db.Float, default=0.0)
    total_score = db.Column(db.Float, default=0.0)
    percentage = db.Column(db.Float, default=0.0)
    time_taken_seconds = db.Column(db.Integer, default=0)
    passed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    quiz = db.relationship("Quiz", back_populates="attempts")
    responses = db.relationship("QuizResponse", back_populates="attempt", lazy="dynamic", cascade="all, delete-orphan")


class QuizResponse(db.Model):
    __tablename__ = "quiz_responses"

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("quiz_attempts.id", ondelete="CASCADE"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    selected_option_id = db.Column(db.Integer, db.ForeignKey("quiz_options.id", ondelete="SET NULL"), nullable=True)
    text_response = db.Column(db.String(255), nullable=True)
    is_correct = db.Column(db.Boolean, default=False)
    marks_awarded = db.Column(db.Float, default=0.0)

    attempt = db.relationship("QuizAttempt", back_populates="responses")
    question = db.relationship("Question", back_populates="responses")
    selected_option = db.relationship("QuizOption")


class AIQuizGeneration(db.Model):
    __tablename__ = "ai_quiz_generations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    module_id = db.Column(db.Integer, db.ForeignKey("learning_modules.id"), nullable=False)
    difficulty = db.Column(db.String(20), default="medium")
    language = db.Column(db.String(10), default="en")
    questions_count = db.Column(db.Integer, default=5)
    generation_status = db.Column(db.String(30), default="success") # success, failed
    model_name = db.Column(db.String(50), default="gpt-4o-mini")
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
