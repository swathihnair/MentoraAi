from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


GRADE_POINTS = {
    "S": 10.0,
    "A+": 9.0,
    "A": 8.5,
    "B+": 8.0,
    "B": 7.5,
    "C+": 7.0,
    "C": 6.5,
    "D": 6.0,
    "P": 5.5,
    "F": 0.0,
    "FE": 0.0,
}


class CourseGradeInput(BaseModel):
    course_code: Optional[str] = None
    subject_name: str = Field(min_length=1, max_length=300)
    credits: float = Field(ge=0, le=20)
    awarded_grade: str = Field(min_length=1, max_length=20)
    is_supplementary: bool = False
    is_repeated: bool = False
    attempt_number: int = Field(default=1, ge=1, le=20)

    @field_validator("awarded_grade")
    @classmethod
    def normalize_grade(cls, value: str) -> str:
        normalized = value.strip().upper().replace(" ", "")
        aliases = {
            "A_PLUS": "A+",
            "AP": "A+",
            "B_PLUS": "B+",
            "BP": "B+",
            "C_PLUS": "C+",
            "CP": "C+",
            "ABSENT": "AB",
            "INCOMPLETE": "I",
            "WITHHELD": "WH",
        }
        normalized = aliases.get(normalized, normalized)
        if normalized not in set(GRADE_POINTS) | {"AB", "I", "WH", "W"}:
            raise ValueError("Unsupported grade")
        return normalized

    @field_validator("course_code")
    @classmethod
    def normalize_course_code(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        value = value.strip().upper()
        return value or None


class SaveSemesterGradeCardInput(BaseModel):
    semester: int = Field(ge=1, le=8)
    file_name: str = Field(min_length=1, max_length=255)
    file_path: str = Field(min_length=1, max_length=500)
    file_size: Optional[int] = Field(default=None, ge=0)
    sgpa: Optional[float] = Field(default=None, ge=0, le=10)
    total_credits: Optional[float] = Field(default=None, ge=0, le=200)
    courses: List[CourseGradeInput] = Field(min_length=1)


class CourseGradeResponse(BaseModel):
    id: UUID
    course_code: Optional[str]
    subject_name: str
    credits: float
    awarded_grade: str
    grade_point: float
    course_status: str
    is_supplementary: bool
    is_repeated: bool
    attempt_number: int

    model_config = {"from_attributes": True}


class SemesterGradeCardResponse(BaseModel):
    id: UUID
    semester: int
    file_name: str
    extraction_status: str
    extraction_warnings: Optional[str]
    sgpa: Optional[float]
    total_credits: Optional[float]
    verified: bool
    verified_at: Optional[datetime]
    courses: List[CourseGradeResponse] = []

    model_config = {"from_attributes": True}


class SemesterExtractionResponse(BaseModel):
    semester: int
    file_name: str
    file_size: int
    file_path: str
    extracted_text_preview: Optional[str] = None
    sgpa: Optional[float] = None
    total_credits: Optional[float] = None
    courses: List[CourseGradeInput]
    warnings: List[str]
    extraction_status: str


class SemesterStatusResponse(BaseModel):
    semester: int
    status: str
    sgpa: Optional[float]
    total_credits: Optional[float]
    grade_card_id: Optional[UUID]


class AcademicDashboardResponse(BaseModel):
    semester_cards: List[SemesterStatusResponse]
    completed_credits: float
    cgpa_credits: float
    credit_points: float
    current_cgpa: Optional[float]
    is_official: bool
    incomplete_reason: Optional[str]
    semesters: List[dict]


class UpcomingSubjectInput(BaseModel):
    subject_name: str = Field(min_length=1, max_length=300)
    course_code: Optional[str] = None
    credits: float = Field(gt=0, le=20)


class RemainingSemesterInput(BaseModel):
    semester: int = Field(ge=1, le=8)
    subjects: List[UpcomingSubjectInput] = Field(min_length=1)


class TargetPredictionInput(BaseModel):
    target_cgpa: float = Field(ge=0, le=10)
    remaining_semesters: List[RemainingSemesterInput] = Field(min_length=1)


class SubjectRecommendation(BaseModel):
    subject_name: str
    course_code: Optional[str]
    credits: float
    recommended_grade: str
    grade_point: float
    minimum_marks: int


class SemesterRecommendation(BaseModel):
    semester: int
    required_sgpa: float
    subjects: List[SubjectRecommendation]


class TargetPredictionResponse(BaseModel):
    target_cgpa: float
    current_cgpa: Optional[float]
    current_credits: float
    remaining_credits: float
    required_remaining_grade_points: float
    required_remaining_gpa: Optional[float]
    achievable: bool
    maximum_possible_cgpa: Optional[float]
    alternative_targets: List[float]
    incomplete_reason: Optional[str]
    semesters: List[SemesterRecommendation]
