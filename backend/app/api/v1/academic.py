import os
import datetime
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.academic import SemesterGradeCard, SemesterCourseGrade
from app.schemas.academic import (
    AcademicDashboardResponse,
    CourseGradeInput,
    SaveSemesterGradeCardInput,
    SemesterExtractionResponse,
    SemesterGradeCardResponse,
    TargetPredictionInput,
    TargetPredictionResponse,
)
from app.services.academic_service import (
    GRADE_POINTS,
    calculate_academic_dashboard,
    course_status,
    extract_text_from_pdf,
    parse_grade_card,
    recommend_subject_grades,
    save_upload_file,
)

router = APIRouter()


@router.post("/grade-cards/extract", response_model=SemesterExtractionResponse)
async def extract_grade_card(
    semester: int = Form(..., ge=1, le=8),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = db.query(SemesterGradeCard).filter(
        SemesterGradeCard.user_id == current_user.id,
        SemesterGradeCard.semester == semester,
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"S{semester} already has a verified grade card.",
        )

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF grade cards are supported.")

    content = await file.read()
    if len(content) > 50 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="PDF exceeds the 50 MB upload limit.")
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")

    text, extraction_warnings = extract_text_from_pdf(content)
    parsed = parse_grade_card(text)
    warnings = extraction_warnings + parsed["warnings"]

    courses = []
    for course in parsed["courses"]:
        try:
            courses.append(CourseGradeInput.model_validate(course))
        except Exception:
            warnings.append(f"Could not validate extracted course: {course.get('subject_name', 'Unknown')}")

    try:
        stored_path, _ = save_upload_file(current_user.id, file.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return SemesterExtractionResponse(
        semester=semester,
        file_name=file.filename,
        file_size=len(content),
        file_path=stored_path,
        extracted_text_preview=text[:2000] if text else None,
        sgpa=parsed["sgpa"],
        total_credits=parsed["total_credits"],
        courses=courses,
        warnings=warnings,
        extraction_status="needs_verification" if courses else "extraction_failed",
    )


@router.post("/grade-cards", response_model=SemesterGradeCardResponse)
def save_grade_card(
    payload: SaveSemesterGradeCardInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = db.query(SemesterGradeCard).filter(
        SemesterGradeCard.user_id == current_user.id,
        SemesterGradeCard.semester == payload.semester,
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"S{payload.semester} already has a grade card.",
        )

    calculated_credits = sum(course.credits for course in payload.courses)
    if payload.total_credits is not None and payload.total_credits <= 0:
        raise HTTPException(status_code=400, detail="Total credits must be greater than zero.")
    if payload.sgpa is not None:
        weighted_points = sum(
            course.credits * GRADE_POINTS.get(course.awarded_grade, 0.0)
            for course in payload.courses
        )
        eligible_credits = sum(course.credits for course in payload.courses)
        calculated_sgpa = weighted_points / eligible_credits if eligible_credits > 0 else 0.0
        if abs(calculated_sgpa - payload.sgpa) > 0.25:
            raise HTTPException(
                status_code=400,
                detail="Entered SGPA differs from subject credits and grades. Please verify the grade card.",
            )

    stored_path = payload.file_path
    if not stored_path.startswith(os.path.abspath(os.path.join("uploads", "academic", str(current_user.id))) + os.sep):
        raise HTTPException(status_code=400, detail="Invalid or unverified upload file.")
    if not os.path.isfile(stored_path):
        raise HTTPException(status_code=400, detail="The uploaded PDF could not be found. Upload it again.")

    card = SemesterGradeCard(
        user_id=current_user.id,
        semester=payload.semester,
        file_name=payload.file_name,
        file_path=stored_path,
        file_size=payload.file_size,
        extraction_status="verified",
        sgpa=payload.sgpa,
        total_credits=payload.total_credits if payload.total_credits is not None else calculated_credits,
        verified=True,
        verified_at=datetime.datetime.utcnow(),
    )
    db.add(card)
    db.flush()

    for course in payload.courses:
        status_name = course_status(course.awarded_grade)
        db.add(SemesterCourseGrade(
            grade_card_id=card.id,
            course_code=course.course_code,
            subject_name=course.subject_name,
            credits=course.credits,
            awarded_grade=course.awarded_grade,
            grade_point=GRADE_POINTS.get(course.awarded_grade, 0.0),
            course_status=status_name,
            is_supplementary=course.is_supplementary,
            is_repeated=course.is_repeated,
            attempt_number=max(
                course.attempt_number,
                2 if course.is_supplementary or course.is_repeated else 1,
            ),
        ))

    db.commit()
    db.refresh(card)
    return SemesterGradeCardResponse.model_validate({
        "id": card.id,
        "semester": card.semester,
        "file_name": card.file_name,
        "extraction_status": card.extraction_status,
        "extraction_warnings": card.extraction_warnings,
        "sgpa": card.sgpa,
        "total_credits": card.total_credits,
        "verified": card.verified,
        "verified_at": card.verified_at,
        "courses": [
            {
                "id": course.id,
                "course_code": course.course_code,
                "subject_name": course.subject_name,
                "credits": course.credits,
                "awarded_grade": course.awarded_grade,
                "grade_point": course.grade_point,
                "course_status": course.course_status,
                "is_supplementary": course.is_supplementary,
                "is_repeated": course.is_repeated,
                "attempt_number": course.attempt_number,
            }
            for course in card.courses
        ],
    })


@router.get("/grade-cards", response_model=list[SemesterGradeCardResponse])
def list_grade_cards(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cards = db.query(SemesterGradeCard).filter(
        SemesterGradeCard.user_id == current_user.id
    ).order_by(SemesterGradeCard.semester).all()
    return [SemesterGradeCardResponse.model_validate(card) for card in cards]


@router.delete("/grade-cards/{semester}")
def delete_grade_card(
    semester: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not 1 <= semester <= 8:
        raise HTTPException(status_code=400, detail="Semester must be between S1 and S8.")
    card = db.query(SemesterGradeCard).filter(
        SemesterGradeCard.user_id == current_user.id,
        SemesterGradeCard.semester == semester,
    ).first()
    if not card:
        raise HTTPException(status_code=404, detail="Grade card not found.")
    db.delete(card)
    db.commit()
    if card.file_path and os.path.isfile(card.file_path):
        os.remove(card.file_path)
    return {"message": f"S{semester} grade card deleted."}


@router.get("/dashboard", response_model=AcademicDashboardResponse)
def academic_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cards = db.query(SemesterGradeCard).filter(
        SemesterGradeCard.user_id == current_user.id,
        SemesterGradeCard.verified == True,
    ).all()
    for card in cards:
        card.courses = db.query(SemesterCourseGrade).filter(
            SemesterCourseGrade.grade_card_id == card.id
        ).all()
    return AcademicDashboardResponse.model_validate(calculate_academic_dashboard(cards))


@router.post("/target-predictor", response_model=TargetPredictionResponse)
def target_predictor(
    payload: TargetPredictionInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cards = db.query(SemesterGradeCard).filter(
        SemesterGradeCard.user_id == current_user.id,
        SemesterGradeCard.verified == True,
    ).all()
    recorded_semesters = {card.semester for card in cards}
    already_recorded = recorded_semesters.intersection(
        semester.semester for semester in payload.remaining_semesters
    )
    if already_recorded:
        semester = min(already_recorded)
        raise HTTPException(
            status_code=400,
            detail=f"S{semester} already has a saved grade card and cannot be predicted as a remaining semester.",
        )
    dashboard = calculate_academic_dashboard(cards)
    current_cgpa = dashboard["current_cgpa"]
    current_credits = dashboard["cgpa_credits"]
    current_points = dashboard["credit_points"]

    remaining_semesters = []
    remaining_credits = 0.0
    for remaining in payload.remaining_semesters:
        semester_subjects = [subject.model_dump() for subject in remaining.subjects]
        semester_credits = sum(subject["credits"] for subject in semester_subjects)
        if any(subject["credits"] <= 0 for subject in semester_subjects):
            raise HTTPException(status_code=400, detail="Every remaining subject must have positive credits.")
        remaining_credits += semester_credits
        remaining_semesters.append({
            "semester": remaining.semester,
            "subjects": semester_subjects,
        })

    if remaining_credits <= 0:
        raise HTTPException(status_code=400, detail="Remaining semesters must contain positive credits.")

    required_remaining_points = payload.target_cgpa * (current_credits + remaining_credits) - current_points
    required_remaining_points = max(0.0, required_remaining_points)
    required_remaining_gpa = required_remaining_points / remaining_credits
    achievable = payload.target_cgpa <= 10 and required_remaining_gpa >= 0 and required_remaining_gpa <= 10

    maximum_remaining_gpa = 10.0
    maximum_cgpa = min(
        10.0,
        (current_points + remaining_credits * maximum_remaining_gpa) / (current_credits + remaining_credits),
    )

    semesters = []
    if achievable:
        for semester in remaining_semesters:
            subject_recommendations = recommend_subject_grades(
                semester["subjects"],
                required_remaining_gpa,
            )
            semester_achieved_points = sum(
                item["credits"] * item["grade_point"]
                for item in subject_recommendations
            )
            semester_credits = sum(item["credits"] for item in subject_recommendations)
            semester_sgpa = round(semester_achieved_points / semester_credits, 2) if semester_credits else 0
            semesters.append({
                "semester": semester["semester"],
                "required_sgpa": round(required_remaining_gpa, 2),
                "subjects": subject_recommendations,
            })
    else:
        for semester in remaining_semesters:
            subject_recommendations = recommend_subject_grades(
                semester["subjects"],
                required_remaining_gpa if required_remaining_gpa <= 10 else 10.0,
            )
            semesters.append({
                "semester": semester["semester"],
                "required_sgpa": round(required_remaining_gpa, 2),
                "subjects": subject_recommendations,
            })

    alternatives = []
    for candidate in (7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0):
        if candidate <= maximum_cgpa + 0.001 and candidate not in alternatives:
            alternatives.append(candidate)

    return TargetPredictionResponse.model_validate({
        "target_cgpa": payload.target_cgpa,
        "current_cgpa": current_cgpa,
        "current_credits": round(current_credits, 2),
        "remaining_credits": round(remaining_credits, 2),
        "required_remaining_grade_points": round(required_remaining_points, 2),
        "required_remaining_gpa": round(required_remaining_gpa, 2) if required_remaining_gpa is not None else None,
        "achievable": achievable,
        "maximum_possible_cgpa": round(maximum_cgpa, 2),
        "alternative_targets": alternatives,
        "incomplete_reason": dashboard["incomplete_reason"],
        "semesters": semesters,
    })
