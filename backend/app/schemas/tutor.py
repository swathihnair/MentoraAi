from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Optional, List


class MessageCreate(BaseModel):
    content: str


class MessageResponse(BaseModel):
    id: UUID
    role: str
    content: str
    created_at: datetime
    was_helpful: Optional[bool] = None
    model_config = {"from_attributes": True}


class MessageFeedback(BaseModel):
    was_helpful: bool
    feedback_text: Optional[str] = None


class ConversationCreate(BaseModel):
    title: Optional[str] = None
    subject: Optional[str] = None
    topic: Optional[str] = None


class ConversationUpdate(BaseModel):
    title: Optional[str] = None
    subject: Optional[str] = None
    topic: Optional[str] = None


class ConversationResponse(BaseModel):
    id: UUID
    title: Optional[str]
    subject: Optional[str]
    topic: Optional[str]
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    model_config = {"from_attributes": True}


class ConversationDetail(ConversationResponse):
    messages: List[MessageResponse] = []


class WeakTopicItem(BaseModel):
    topic: str
    subject: Optional[str] = None
    occurrence_count: int
    last_occurred: datetime
    model_config = {"from_attributes": True}


class RevisionSuggestion(BaseModel):
    topic: str
    suggestion: str
    priority: str


class LearningMemoryResponse(BaseModel):
    weak_topics: List[WeakTopicItem]
    revision_suggestions: List[RevisionSuggestion]
    total_questions_asked: int
    topics_mastered: int


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[UUID] = None
    subject: Optional[str] = None
    topic: Optional[str] = None


class ChatResponse(BaseModel):
    conversation_id: UUID
    user_message: MessageResponse
    assistant_message: MessageResponse
    weak_topics_updated: List[str] = []
