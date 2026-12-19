from fastapi import APIRouter
from app.api.v1 import auth, profile, tutor
from app.api.v1 import coding, career, academic, students, ats
from app.api.v1 import leetcode as leetcode_api
from app.api.v1 import planner, planner_availability
import app.api.v1.study_hub as study_hub_module

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(profile.router, prefix="/profile", tags=["Profile"])
api_router.include_router(tutor.router, prefix="/tutor", tags=["AI Tutor"])
api_router.include_router(study_hub_module.router, prefix="/study", tags=["Study Hub"])
api_router.include_router(coding.router, prefix="/coding", tags=["Coding"])
api_router.include_router(career.router, prefix="/career", tags=["Career"])
api_router.include_router(leetcode_api.router, prefix="/leetcode", tags=["LeetCode Analysis"])
api_router.include_router(academic.router, prefix="/academic", tags=["Academic"])
api_router.include_router(planner.router, prefix="/planner", tags=["Study Planner"])
api_router.include_router(planner_availability.router, prefix="/planner", tags=["Study Planner"])
api_router.include_router(students.router, prefix="/students", tags=["Students"])
api_router.include_router(ats.router, prefix="/ats", tags=["ATS Resume Analyzer"])
