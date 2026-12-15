from fastapi import APIRouter

from app.api.v1 import auth, profile, coding, career, leetcode

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(profile.router, prefix="/profile", tags=["Profile"])
api_router.include_router(coding.router, prefix="/coding", tags=["Coding"])
api_router.include_router(career.router, prefix="/career", tags=["Career"])
api_router.include_router(leetcode.router)
