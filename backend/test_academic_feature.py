from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.services.academic_service import (
    GRADE_POINTS,
    calculate_academic_dashboard,
    parse_grade_card,
    recommend_subject_grades,
)
from app.schemas.academic import UpcomingSubjectInput


def test_target_prediction_subject_credits_must_be_whole_numbers():
    assert UpcomingSubjectInput(subject_name="Math", credits=3).credits == 3
    assert UpcomingSubjectInput(subject_name="Math", credits=5).credits == 5
    with pytest.raises(ValidationError):
        UpcomingSubjectInput(subject_name="Math", credits=3.5)
    with pytest.raises(ValidationError):
        UpcomingSubjectInput(subject_name="Math", credits=6)


def test_parse_grade_card_extracts_sgpa_credits_and_course():
    text = """
    SEMESTER SGPA : 8.25
    TOTAL CREDITS : 20
    CET203 DATA STRUCTURES 4 A
    MAT201 LINEAR ALGEBRA 3 B+
    """
    parsed = parse_grade_card(text)
    assert parsed["sgpa"] == 8.25
    assert parsed["total_credits"] == 20
    assert any(course["course_code"] == "CET203" for course in parsed["courses"])


def test_parse_grade_card_reads_grade_before_credits_and_keeps_zero_credit_course():
    text = """
    Course Name Code Grade Credits
    EQUATIONS AND TRANSFORMSMAT102 A 4.0 May 2024
    PROFESSIONAL COMMUNICATION HUN102 P 0.0 May 2024
    Total Credits Earned21
    Total Credits in the Semester21
    """
    parsed = parse_grade_card(text)
    courses = {course["course_code"]: course for course in parsed["courses"]}
    assert courses["MAT102"]["awarded_grade"] == "A"
    assert courses["MAT102"]["credits"] == 4.0
    assert courses["MAT102"]["subject_name"] == "EQUATIONS AND TRANSFORMS"
    assert courses["HUN102"]["awarded_grade"] == "P"
    assert courses["HUN102"]["credits"] == 0.0
    assert parsed["total_credits"] == 21.0


def test_parse_grade_card_recognizes_plus_grades_in_both_column_orders():
    text = """
    MAT101 LINEAR ALGEBRA 4 A+
    PH201 ENGINEERING PHYSICS B+ 3.0
    CST201 DATA STRUCTURES 4 C+
    """
    parsed = parse_grade_card(text)
    grades = {course["course_code"]: course["awarded_grade"] for course in parsed["courses"]}
    assert grades == {
        "MAT101": "A+",
        "PH201": "B+",
        "CST201": "C+",
    }


def test_dashboard_uses_credit_weighted_cgpa():
    course1 = SimpleNamespace(
        subject_name="Math",
        course_code="MAT101",
        credits=4,
        grade_point=9,
        course_status="passed",
        attempt_number=1,
    )
    course2 = SimpleNamespace(
        subject_name="Physics",
        course_code="PHY101",
        credits=2,
        grade_point=8,
        course_status="passed",
        attempt_number=1,
    )
    card = SimpleNamespace(
        semester=1,
        verified=True,
        id="card-1",
        total_credits=6,
        courses=[course1, course2],
    )
    result = calculate_academic_dashboard([card])
    assert result["completed_credits"] == 6
    assert result["credit_points"] == 52
    assert result["current_cgpa"] == 8.67
    assert result["is_official"] is True


def test_failed_course_makes_cgpa_incomplete():
    failed = SimpleNamespace(
        subject_name="Algorithms",
        course_code="CST301",
        credits=4,
        grade_point=0,
        course_status="failed",
        attempt_number=1,
    )
    card = SimpleNamespace(
        semester=3,
        verified=True,
        id="card-3",
        total_credits=4,
        courses=[failed],
    )
    result = calculate_academic_dashboard([card])
    assert result["is_official"] is False
    assert "failed/incomplete" in result["incomplete_reason"]
    assert result["semester_cards"][2]["sgpa"] == 0
    assert result["current_cgpa"] == 0
    assert result["cgpa_credits"] == 4


def test_sgpa_uses_registered_credits_with_failed_course_grade_point_zero():
    courses = [
        SimpleNamespace(
            subject_name="Math",
            course_code="MAT101",
            credits=4,
            grade_point=8,
            course_status="passed",
            attempt_number=1,
        ),
        SimpleNamespace(
            subject_name="Physics",
            course_code="PHY101",
            credits=4,
            grade_point=0,
            course_status="failed",
            attempt_number=1,
        ),
    ]
    card = SimpleNamespace(
        semester=1,
        verified=True,
        id="card-1",
        total_credits=8,
        courses=courses,
    )
    result = calculate_academic_dashboard([card])
    assert result["semester_cards"][0]["sgpa"] == 4
    assert result["current_cgpa"] == 4
    assert result["credit_points"] == 32


def test_repeated_course_uses_latest_attempt_once():
    failed = SimpleNamespace(
        subject_name="Algorithms",
        course_code="CST301",
        credits=4,
        grade_point=0,
        course_status="failed",
        attempt_number=1,
    )
    passed = SimpleNamespace(
        subject_name="Algorithms",
        course_code="CST301",
        credits=4,
        grade_point=8,
        course_status="passed",
        attempt_number=2,
    )
    cards = [
        SimpleNamespace(semester=1, verified=True, id="card-1", total_credits=4, courses=[failed]),
        SimpleNamespace(semester=3, verified=True, id="card-3", total_credits=4, courses=[passed]),
    ]
    result = calculate_academic_dashboard(cards)
    assert result["cgpa_credits"] == 4
    assert result["completed_credits"] == 4
    assert result["current_cgpa"] == 8
    assert result["is_official"] is True


def test_target_recommendations_use_feasible_grades():
    subjects = [
        {"subject_name": "Math", "course_code": "MAT101", "credits": 4},
        {"subject_name": "Data Structures", "course_code": "CST201", "credits": 4},
    ]
    recommendations = recommend_subject_grades(subjects, 8.0)
    assert len(recommendations) == 2
    weighted = sum(item["credits"] * item["grade_point"] for item in recommendations)
    assert weighted / 8 >= 8.0
    assert any(item["recommended_grade"] != recommendations[0]["recommended_grade"] for item in recommendations[1:])
