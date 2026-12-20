"""Student signup endpoints."""

from fastapi import APIRouter, HTTPException, status, Query
from typing import Optional, Dict, Any
import logging
import json

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/student-signup")
async def create_student_signup(
    student_id: str = Query(..., description="Student ID (primary key)"),
    email: str = Query(..., description="Student email"),
    full_name: str = Query(..., description="Student full name"),
    dream_role: str = Query("software-engineer", description="Career goal"),
    additional_info: Optional[str] = Query(None, description="JSON additional info")
):
    """
    Create student signup record directly in Supabase.
    Uses direct HTTP request to Supabase REST API.
    """
    try:
        import requests
        from app.core.config import settings
        
        # Parse additional_info if provided
        additional_data = {}
        if additional_info:
            try:
                additional_data = json.loads(additional_info)
            except:
                additional_data = {}
        
        # Prepare data
        data = {
            "student_id": student_id,
            "email": email,
            "full_name": full_name,
            "dream_role": dream_role,
            "additional_info": additional_data,
            "status": "active"
        }
        
        # Direct HTTP call to Supabase
        supabase_url = settings.SUPABASE_URL
        supabase_key = settings.SUPABASE_KEY
        
        # Insert using REST API
        url = f"{supabase_url}/rest/v1/student_signups"
        headers = {
            "apikey": supabase_key,
            "Authorization": f"Bearer {supabase_key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }
        
        logger.info(f"Inserting to Supabase: {data}")
        logger.info(f"URL: {url}")
        logger.info(f"Headers: apikey={supabase_key[:20]}...")
        
        response = requests.post(url, json=data, headers=headers, timeout=10)
        
        logger.info(f"Supabase Response Status: {response.status_code}")
        logger.info(f"Supabase Response: {response.text}")
        
        if response.status_code not in [200, 201]:
            error_detail = response.text
            logger.error(f"Supabase error: {error_detail}")
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Supabase error: {error_detail}"
            )
        
        result = response.json()
        logger.info(f"Successfully inserted: {result}")
        
        return {
            "success": True,
            "message": "Student signup created successfully",
            "data": result[0] if isinstance(result, list) else result
        }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating student signup: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )


@router.get("/student-signup/{student_id}")
async def get_student_signup(student_id: str):
    """Get student signup by ID using direct Supabase API."""
    try:
        import requests
        from app.core.config import settings
        
        supabase_url = settings.SUPABASE_URL
        supabase_key = settings.SUPABASE_KEY
        
        url = f"{supabase_url}/rest/v1/student_signups?student_id=eq.{student_id}"
        headers = {
            "apikey": supabase_key,
            "Authorization": f"Bearer {supabase_key}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail="Failed to fetch student"
            )
        
        result = response.json()
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found"
            )
        
        return {
            "success": True,
            "data": result[0]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving student: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )


@router.get("/students-list")
async def list_students(limit: int = Query(50), offset: int = Query(0)):
    """List all students using direct Supabase API."""
    try:
        import requests
        from app.core.config import settings
        
        supabase_url = settings.SUPABASE_URL
        supabase_key = settings.SUPABASE_KEY
        
        url = f"{supabase_url}/rest/v1/student_signups?limit={limit}&offset={offset}"
        headers = {
            "apikey": supabase_key,
            "Authorization": f"Bearer {supabase_key}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail="Failed to list students"
            )
        
        result = response.json()
        
        return {
            "success": True,
            "data": result,
            "count": len(result)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing students: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )
