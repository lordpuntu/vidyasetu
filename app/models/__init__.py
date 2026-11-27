"""VidyaSetu Models – Central Package Registry for all phases."""
from .user import User, Role
from .school import School, SchoolAssignment
from .audit import AuditLog
from .curriculum import AcademicYear, SyllabusVersion, SchoolClass, Stream, Subject, Chapter, Topic, LearningModule
from .resource import Resource, VideoLesson, Bookmark
from .progress import LearningProgress, ModuleCompletion, ReadingProgress, VideoProgress, StudentActivity
from .translation import Language, UserPreference, ResourceTranslation, ModuleTranslation, TranslationHistory
from .ai_tutor import AIConversation, AIMessage, RetrievalSource
from .quiz import Quiz, Question, QuizOption, QuizAttempt, QuizResponse, AIQuizGeneration
from .audio import AudioResource, AudioProgress, SpeechGenerationHistory

__all__ = [
    "User",
    "Role",
    "School",
    "SchoolAssignment",
    "AuditLog",
    "AcademicYear",
    "SyllabusVersion",
    "SchoolClass",
    "Stream",
    "Subject",
    "Chapter",
    "Topic",
    "LearningModule",
    "Resource",
    "VideoLesson",
    "Bookmark",
    "LearningProgress",
    "ModuleCompletion",
    "ReadingProgress",
    "VideoProgress",
    "StudentActivity",
    "Language",
    "UserPreference",
    "ResourceTranslation",
    "ModuleTranslation",
    "TranslationHistory",
    "AIConversation",
    "AIMessage",
    "RetrievalSource",
    "Quiz",
    "Question",
    "QuizOption",
    "QuizAttempt",
    "QuizResponse",
    "AIQuizGeneration",
    "AudioResource",
    "AudioProgress",
    "SpeechGenerationHistory",
]
