"""Student signup and profile service with Supabase integration."""

from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class StudentService:
    """Service for managing student profiles in Supabase."""
    
    TABLE_NAME = "student_signups"
    
    @classmethod
    def _get_client(cls):
        """Get Supabase client with lazy import."""
        from app.services.supabase_service import SupabaseService
        return SupabaseService.get_client()
    
    @classmethod
    def create_student_signup(
        cls,
        student_id: str,
        email: str,
        full_name: str,
        dream_role: Optional[str] = None,
        additional_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new student signup record in Supabase.
        
        Args:
            student_id: Unique student ID (primary key)
            email: Student email
            full_name: Student full name
            dream_role: Career aspiration
            additional_data: Any additional data to store
            
        Returns:
            Created record or error dict
        """
        try:
            client = cls._get_client()
            
            data = {
                "student_id": student_id,
                "email": email,
                "full_name": full_name,
                "dream_role": dream_role or "software-engineer",
                "additional_info": additional_data or {},
                "status": "active"
            }
            
            response = client.table(cls.TABLE_NAME).insert(data).execute()
            logger.info(f"Student signup created: {student_id}")
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Error creating student signup: {str(e)}")
            return {"success": False, "error": str(e)}
    
    @classmethod
    def get_student_signup(cls, student_id: str) -> Dict[str, Any]:
        """
        Retrieve a student signup record by student_id.
        
        Args:
            student_id: Student ID to retrieve
            
        Returns:
            Student record or error dict
        """
        try:
            client = cls._get_client()
            response = client.table(cls.TABLE_NAME).select("*").eq(
                "student_id", student_id
            ).execute()
            
            if response.data:
                logger.info(f"Student signup retrieved: {student_id}")
                return {"success": True, "data": response.data[0]}
            else:
                logger.warning(f"Student signup not found: {student_id}")
                return {"success": False, "error": "Student not found"}
        except Exception as e:
            logger.error(f"Error retrieving student signup: {str(e)}")
            return {"success": False, "error": str(e)}
    
    @classmethod
    def get_student_by_email(cls, email: str) -> Dict[str, Any]:
        """
        Retrieve a student signup record by email.
        
        Args:
            email: Email to search for
            
        Returns:
            Student record or error dict
        """
        try:
            client = cls._get_client()
            response = client.table(cls.TABLE_NAME).select("*").eq("email", email).execute()
            
            if response.data:
                logger.info(f"Student signup retrieved by email: {email}")
                return {"success": True, "data": response.data[0]}
            else:
                logger.warning(f"Student signup not found with email: {email}")
                return {"success": False, "error": "Student not found"}
        except Exception as e:
            logger.error(f"Error retrieving student by email: {str(e)}")
            return {"success": False, "error": str(e)}
    
    @classmethod
    def update_student_signup(
        cls,
        student_id: str,
        update_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update a student signup record.
        
        Args:
            student_id: Student ID to update
            update_data: Data to update
            
        Returns:
            Updated record or error dict
        """
        try:
            client = cls._get_client()
            response = client.table(cls.TABLE_NAME).update(update_data).eq(
                "student_id", student_id
            ).execute()
            
            logger.info(f"Student signup updated: {student_id}")
            return {"success": True, "data": response.data}
        except Exception as e:
            logger.error(f"Error updating student signup: {str(e)}")
            return {"success": False, "error": str(e)}
    
    @classmethod
    def delete_student_signup(cls, student_id: str) -> Dict[str, Any]:
        """
        Delete a student signup record.
        
        Args:
            student_id: Student ID to delete
            
        Returns:
            Success status
        """
        try:
            client = cls._get_client()
            client.table(cls.TABLE_NAME).delete().eq("student_id", student_id).execute()
            
            logger.info(f"Student signup deleted: {student_id}")
            return {"success": True, "message": "Student signup deleted"}
        except Exception as e:
            logger.error(f"Error deleting student signup: {str(e)}")
            return {"success": False, "error": str(e)}
    
    @classmethod
    def list_all_students(cls, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """
        List all student signups with pagination.
        
        Args:
            limit: Number of records to fetch
            offset: Number of records to skip
            
        Returns:
            List of students or error dict
        """
        try:
            client = cls._get_client()
            response = client.table(cls.TABLE_NAME).select("*").range(
                offset, offset + limit - 1
            ).execute()
            
            logger.info(f"Listed {len(response.data)} student signups")
            return {"success": True, "data": response.data, "count": len(response.data)}
        except Exception as e:
            logger.error(f"Error listing students: {str(e)}")
            return {"success": False, "error": str(e)}
    
    @classmethod
    def search_students(
        cls,
        query: str,
        search_field: str = "full_name"
    ) -> Dict[str, Any]:
        """
        Search students by a specific field.
        
        Args:
            query: Search query
            search_field: Field to search in (full_name, email, student_id)
            
        Returns:
            Matching students or error dict
        """
        try:
            client = cls._get_client()
            response = client.table(cls.TABLE_NAME).select("*").ilike(
                search_field, f"%{query}%"
            ).execute()
            
            logger.info(f"Search found {len(response.data)} students")
            return {"success": True, "data": response.data, "count": len(response.data)}
        except Exception as e:
            logger.error(f"Error searching students: {str(e)}")
            return {"success": False, "error": str(e)}
