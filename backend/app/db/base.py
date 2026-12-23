# Import all models here for Alembic
from app.db.base_class import Base
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.subject import Subject, SubjectUnit, Topic
from app.models.learning_resource import LearningResource, DocumentChunk
from app.models.tutor import TutorConversation, TutorMessage
from app.models.learning_event import LearningEvent, TopicMastery, MistakeRecord
from app.models.academic import Attendance, Assessment, Assignment, Exam
from app.models.planner import StudyAvailabilityPreferences, StudyPlan, StudySession
from app.models.flashcard import Flashcard, FlashcardProgress
from app.models.quiz import Quiz, QuizAttempt, QuizQuestion
from app.models.coding import CodingActivity, Skill
from app.models.resume import Resume, ResumeAnalysis
from app.models.ats_analysis import ATSAnalysis, ATSSuggestion, CorrectedResume
from app.models.career import CareerReadinessProfile, GitHubAnalysis, RoleRequirement, ImprovementRoadmap, CareerReadinessHistory
from app.models.notification import Notification
from app.models.academic import SemesterGradeCard, SemesterCourseGrade

