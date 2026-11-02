import sys
sys.path.insert(0, '.')

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.core.security import get_password_hash

# Test signup
db = SessionLocal()

try:
    # Check if user exists
    existing = db.query(User).filter(User.email == "test@example.com").first()
    if existing:
        print("❌ User already exists, deleting...")
        db.delete(existing)
        db.commit()
    
    # Create user
    print("Creating user...")
    user = User(
        email="test@example.com",
        full_name="Test User",
        hashed_password=get_password_hash("test123")
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"✅ User created: {user.id}")
    
    # Create profile
    print("Creating profile...")
    profile = StudentProfile(user_id=user.id)
    db.add(profile)
    db.commit()
    print(f"✅ Profile created: {profile.id}")
    
    print("\n✅ SIGNUP TEST SUCCESSFUL!")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
