import sys
sys.path.insert(0, '.')

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.core.security import verify_password, create_access_token
from datetime import timedelta
from app.core.config import settings

db = SessionLocal()

try:
    # Find user
    user = db.query(User).filter(User.email == "swathi.h.2005@gmail.com").first()
    
    if not user:
        print("❌ User not found")
    else:
        print(f"✅ User found: {user.email}")
        print(f"ID: {user.id}")
        print(f"Name: {user.full_name}")
        print(f"Active: {user.is_active}")
        
        # Test password
        if verify_password("mentora123", user.hashed_password):
            print("✅ Password verified!")
            
            # Generate token
            token = create_access_token(
                data={"sub": str(user.id)},
                expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
            )
            print(f"✅ Token generated: {token[:50]}...")
            
            print("\n✅ SIGNIN WOULD SUCCEED!")
        else:
            print("❌ Password verification failed")
        
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
