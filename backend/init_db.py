"""
Initialize database schema
"""
from app.db.session import engine
from app.db.base_class import Base

# Import all models to register them
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.coding import *
from app.models.career import *
from app.models.learning_resource import *
from app.models.learning_event import *
from app.models.quiz import *
from app.models.flashcard import *
from app.models.planner import *
from app.models.resume import *
from app.models.notification import *
from app.models.tutor import *
from app.models.subject import *
from app.models.academic import *

# Create all tables
Base.metadata.create_all(bind=engine)
print("Database schema created successfully!")
