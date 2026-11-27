import pytest
from app.models.curriculum import SchoolClass, Subject, LearningModule
from app.models.progress import ModuleCompletion
from app.services.ai_service import AIService
from extensions import db

def test_curriculum_and_classes(app):
    classes = SchoolClass.query.all()
    # At least Classes 1 through 12
    assert len(classes) >= 12
    c10 = SchoolClass.query.filter_by(class_number=10).first()
    assert c10 is not None
    assert c10.has_streams is False
    c12 = SchoolClass.query.filter_by(class_number=12).first()
    assert c12 is not None
    assert c12.has_streams is True

def test_rag_retrieval(app):
    results = AIService.retrieve_approved_context(class_id=10, subject_id=None, chapter_id=None, query="Real Numbers")
    assert len(results) >= 1
    assert "Real Numbers" in results[0]["title"] or "Real Numbers" in results[0]["excerpt"]

def test_quiz_completion_enforcement(app, student_user):
    mod = LearningModule.query.first()
    assert mod is not None

    # 1. Must fail before module completion
    quiz = AIService.generate_quiz_for_module(user_id=student_user.id, module_id=mod.id)
    assert quiz is None

    # 2. Mark completed
    comp = ModuleCompletion(user_id=student_user.id, module_id=mod.id, is_completed=True)
    db.session.add(comp)
    db.session.commit()

    # 3. Must succeed after module completion
    quiz = AIService.generate_quiz_for_module(user_id=student_user.id, module_id=mod.id)
    assert quiz is not None
    assert quiz.questions.count() == 5
