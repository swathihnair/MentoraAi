from datetime import date, time
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator


PlannerDifficulty = Literal["easy", "medium", "hard"]
TopicStatus = Literal["not_started", "in_progress", "completed"]
ExamEventType = Literal["university_exam", "internal_exam", "class_test", "lab_exam"]


class SubjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    code: Optional[str] = Field(default=None, max_length=255)
    semester: int = Field(ge=1)
    credits: Optional[int] = Field(default=None, ge=1)
    difficulty_level: PlannerDifficulty = "medium"
    description: Optional[str] = None

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Subject name is required")
        return normalized

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        normalized = value.strip().upper()
        return normalized or None


class SubjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    code: Optional[str] = Field(default=None, max_length=255)
    semester: Optional[int] = Field(default=None, ge=1)
    credits: Optional[int] = Field(default=None, ge=1)
    difficulty_level: Optional[PlannerDifficulty] = None
    description: Optional[str] = None

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            raise ValueError("Subject name is required")
        return normalized

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        normalized = value.strip().upper()
        return normalized or None


class TopicCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    difficulty_level: PlannerDifficulty = "medium"

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Topic name is required")
        return normalized


class TopicUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    difficulty_level: Optional[PlannerDifficulty] = None
    status: Optional[TopicStatus] = None
    is_weak_area: Optional[bool] = None

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            raise ValueError("Topic name is required")
        return normalized


class SubjectUnitInput(BaseModel):
    name: str = Field(min_length=1, max_length=255)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Unit name is required")
        return normalized


class SubjectUnitUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            raise ValueError("Unit name is required")
        return normalized


class TopicResponse(BaseModel):
    id: UUID
    unit_id: Optional[UUID]
    name: str
    description: Optional[str]
    difficulty_level: Optional[str]
    status: str
    is_weak_area: bool

    model_config = {"from_attributes": True}


class SubjectUnitResponse(BaseModel):
    id: UUID
    name: str
    topics: list[TopicResponse] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class SubjectResponse(BaseModel):
    id: UUID
    name: str
    code: Optional[str]
    semester: Optional[int]
    credits: Optional[int]
    difficulty_level: Optional[str]
    description: Optional[str]
    units: list[SubjectUnitResponse] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class ExamConfigurationInput(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    event_type: ExamEventType
    event_date: date
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    all_day: bool = False
    subject_ids: list[UUID] = Field(min_length=1)
    topic_ids: list[UUID] = Field(min_length=1)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Exam title is required")
        return normalized

    @model_validator(mode="after")
    def validate_times_and_ids(self):
        if len(set(self.subject_ids)) != len(self.subject_ids):
            raise ValueError("Subject selections must not contain duplicates")
        if len(set(self.topic_ids)) != len(self.topic_ids):
            raise ValueError("Topic selections must not contain duplicates")
        if not self.all_day:
            if self.start_time is None or self.end_time is None:
                raise ValueError("Start and end times are required for timed events")
            if self.end_time <= self.start_time:
                raise ValueError("End time must be after start time")
        return self


class ExamConfigurationResponse(BaseModel):
    id: UUID
    calendar_event_id: str
    title: str
    event_type: str
    event_date: date
    subject_ids: list[UUID]
    topic_ids: list[UUID]
