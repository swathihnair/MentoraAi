import sys
sys.path.insert(0, '.')

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.core.security import get_password_hash

# Account details
EMAIL = "swathi.h.2005@gmail.com"
PASSWORD = "mentora123"
FULL_NAME = "Swathi"

db = SessionLocal()

try:
    # Check if user already exists
    existing = db.query(User).filter(User.email == EMAIL).first()
    if existing:
        print(f"✅ Account already exists!")
        print(f"\n📧 Email: {EMAIL}")
        print(f"🔑 Password: {PASSWORD}")
        print(f"\n🌐 Login at: http://localhost:5173/signin")
    else:
        # Create user
        print("Creating your account...")
        user = User(
            email=EMAIL,
            full_name=FULL_NAME,
            hashed_password=get_password_hash(PASSWORD),
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Create profile
        profile = StudentProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        
        print("\n" + "="*50)
        print("✅ ACCOUNT CREATED SUCCESSFULLY!")
        print("="*50)
        print(f"\n📧 Email: {EMAIL}")
        print(f"🔑 Password: {PASSWORD}")
        print(f"👤 Name: {FULL_NAME}")
        print(f"\n🌐 Login URL: http://localhost:5173/signin")
        print("\nSteps:")
        print("1. Open http://localhost:5173/signin")
        print(f"2. Enter email: {EMAIL}")
        print(f"3. Enter password: {PASSWORD}")
        print("4. Click 'Sign In'")
        print("="*50)
        
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
