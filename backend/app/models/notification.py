import uuid
from datetime import datetime
from sqlalchemy import Column, String, ForeignKey, DateTime, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    notification_type = Column(String)  # reminder, achievement, update, alert
    
    priority = Column(String, default="normal")  # low, normal, high
    
    is_read = Column(Boolean, default=False)
    action_url = Column(String)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    # user = relationship("User", back_populates="notifications")
