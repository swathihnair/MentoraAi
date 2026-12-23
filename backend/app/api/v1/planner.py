from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.academic import Exam
from app.models.learning_event import TopicMastery
from app.models.subject import Subject, SubjectUnit, Topic
from app.models.user import User
from app.schemas.planner import (
    ExamConfigurationInput,
    ExamConfigurationResponse,
    SubjectCreate,
    SubjectResponse,
    SubjectUnitInput,
    SubjectUnitResponse,
    SubjectUnitUpdate,
    SubjectUpdate,
    TopicCreate,
    TopicResponse,
    TopicUpdate,
)


router = APIRouter()


def _commit_or_conflict(db: Session, message: str) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=message) from exc


def _owned_subject(db: Session, user_id: UUID, subject_id: UUID) -> Subject:
    subject = (
        db.query(Subject)
        .options(selectinload(Subject.units).selectinload(SubjectUnit.topics))
        .filter(Subject.id == subject_id, Subject.user_id == user_id)
        .first()
    )
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject


def _owned_unit(db: Session, user_id: UUID, unit_id: UUID) -> SubjectUnit:
    unit = (
        db.query(SubjectUnit)
        .join(Subject, Subject.id == SubjectUnit.subject_id)
        .filter(SubjectUnit.id == unit_id, Subject.user_id == user_id)
        .first()
    )
    if unit is None:
        raise HTTPException(status_code=404, detail="Unit not found")
    return unit


def _owned_topic(db: Session, user_id: UUID, topic_id: UUID) -> Topic:
    topic = (
        db.query(Topic)
        .join(Subject, Subject.id == Topic.subject_id)
        .filter(Topic.id == topic_id, Subject.user_id == user_id)
        .first()
    )
    if topic is None:
        raise HTTPException(status_code=404, detail="Topic not found")
    return topic


def _exam_response(exam: Exam) -> ExamConfigurationResponse:
    return ExamConfigurationResponse(
        id=exam.id,
        calendar_event_id=exam.calendar_event_id,
        title=exam.title,
        event_type=exam.exam_type or "",
        event_date=exam.exam_date.date(),
        subject_ids=[subject.id for subject in exam.subjects],
        topic_ids=[topic.id for topic in exam.topics],
    )


@router.get("/subjects", response_model=list[SubjectResponse])
def list_subjects(
    semester: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Subject)
        .options(selectinload(Subject.units).selectinload(SubjectUnit.topics))
        .filter(Subject.user_id == current_user.id)
    )
    if semester is not None:
        query = query.filter(Subject.semester == semester)
    return query.order_by(Subject.semester, Subject.name).all()


@router.post("/subjects", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
def create_subject(
    payload: SubjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    subject = Subject(user_id=current_user.id, **payload.model_dump())
    db.add(subject)
    _commit_or_conflict(db, "A subject with this name or code already exists in this semester")
    return _owned_subject(db, current_user.id, subject.id)


@router.put("/subjects/{subject_id}", response_model=SubjectResponse)
def update_subject(
    subject_id: UUID,
    payload: SubjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    subject = _owned_subject(db, current_user.id, subject_id)
    updates = payload.model_dump(exclude_unset=True)
    if any(updates.get(field) is None for field in ("name", "semester", "difficulty_level") if field in updates):
        raise HTTPException(status_code=422, detail="Name, semester, and difficulty cannot be empty")
    for field, value in updates.items():
        setattr(subject, field, value)
    if updates:
        _commit_or_conflict(db, "A subject with this name or code already exists in this semester")
    return _owned_subject(db, current_user.id, subject.id)


@router.delete("/subjects/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(
    subject_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    subject = _owned_subject(db, current_user.id, subject_id)
    if subject.exam_records:
        raise HTTPException(status_code=409, detail="Remove this subject from its exam configurations first")

    topics = db.query(Topic).filter(Topic.subject_id == subject.id).all()
    if any(topic.exams for topic in topics):
        raise HTTPException(status_code=409, detail="Remove these topics from exam configurations first")
    topic_ids = [topic.id for topic in topics]
    if topic_ids:
        other_mastery = (
            db.query(TopicMastery.id)
            .filter(TopicMastery.topic_id.in_(topic_ids), TopicMastery.user_id != current_user.id)
            .first()
        )
        if other_mastery:
            raise HTTPException(status_code=409, detail="This subject is referenced by another user's progress")
        db.query(TopicMastery).filter(
            TopicMastery.topic_id.in_(topic_ids),
            TopicMastery.user_id == current_user.id,
        ).delete(synchronize_session=False)
        for topic in topics:
            db.delete(topic)
    db.query(SubjectUnit).filter(SubjectUnit.subject_id == subject.id).delete(synchronize_session=False)
    db.delete(subject)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/subjects/{subject_id}/units", response_model=SubjectUnitResponse, status_code=status.HTTP_201_CREATED)
def create_unit(
    subject_id: UUID,
    payload: SubjectUnitInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    subject = _owned_subject(db, current_user.id, subject_id)
    unit = SubjectUnit(subject_id=subject.id, name=payload.name)
    db.add(unit)
    _commit_or_conflict(db, "A unit with this name already exists in this subject")
    db.refresh(unit)
    return unit


@router.put("/units/{unit_id}", response_model=SubjectUnitResponse)
def update_unit(
    unit_id: UUID,
    payload: SubjectUnitUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    unit = _owned_unit(db, current_user.id, unit_id)
    if "name" in payload.model_fields_set:
        if payload.name is None:
            raise HTTPException(status_code=422, detail="Unit name cannot be empty")
        unit.name = payload.name
        _commit_or_conflict(db, "A unit with this name already exists in this subject")
    db.refresh(unit)
    return unit


@router.delete("/units/{unit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_unit(
    unit_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    unit = _owned_unit(db, current_user.id, unit_id)
    if db.query(Topic.id).filter(Topic.unit_id == unit.id).first():
        raise HTTPException(status_code=409, detail="Move or remove this unit's topics before deleting it")
    db.delete(unit)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/units/{unit_id}/topics", response_model=TopicResponse, status_code=status.HTTP_201_CREATED)
def create_topic(
    unit_id: UUID,
    payload: TopicCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    unit = _owned_unit(db, current_user.id, unit_id)
    topic = Topic(
        subject_id=unit.subject_id,
        unit_id=unit.id,
        **payload.model_dump(),
    )
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic


@router.put("/topics/{topic_id}", response_model=TopicResponse)
def update_topic(
    topic_id: UUID,
    payload: TopicUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = _owned_topic(db, current_user.id, topic_id)
    updates = payload.model_dump(exclude_unset=True)
    if any(
        updates.get(field) is None
        for field in ("name", "difficulty_level", "status", "is_weak_area")
        if field in updates
    ):
        raise HTTPException(status_code=422, detail="Name, difficulty, status, and weak-area selection cannot be empty")
    for field, value in updates.items():
        setattr(topic, field, value)
    if updates:
        db.commit()
    db.refresh(topic)
    return topic


@router.delete("/topics/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_topic(
    topic_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = _owned_topic(db, current_user.id, topic_id)
    if topic.exams:
        raise HTTPException(status_code=409, detail="Remove this topic from its exam configurations first")
    other_mastery = (
        db.query(TopicMastery.id)
        .filter(TopicMastery.topic_id == topic.id, TopicMastery.user_id != current_user.id)
        .first()
    )
    if other_mastery:
        raise HTTPException(status_code=409, detail="This topic is referenced by another user's progress")
    db.query(TopicMastery).filter(
        TopicMastery.topic_id == topic.id,
        TopicMastery.user_id == current_user.id,
    ).delete(synchronize_session=False)
    db.delete(topic)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/exam-configurations", response_model=list[ExamConfigurationResponse])
def list_exam_configurations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exams = (
        db.query(Exam)
        .options(selectinload(Exam.subjects), selectinload(Exam.topics))
        .filter(Exam.user_id == current_user.id, Exam.calendar_event_id.isnot(None))
        .all()
    )
    return [_exam_response(exam) for exam in exams]


@router.put(
    "/calendar-events/{calendar_event_id}/exam-configuration",
    response_model=ExamConfigurationResponse,
)
def save_exam_configuration(
    calendar_event_id: str,
    payload: ExamConfigurationInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not calendar_event_id or len(calendar_event_id) > 36:
        raise HTTPException(status_code=422, detail="Invalid calendar event ID")

    subjects = (
        db.query(Subject)
        .filter(Subject.user_id == current_user.id, Subject.id.in_(payload.subject_ids))
        .all()
    )
    if len(subjects) != len(payload.subject_ids):
        raise HTTPException(status_code=404, detail="One or more subjects were not found")

    topics = (
        db.query(Topic)
        .join(Subject, Subject.id == Topic.subject_id)
        .filter(
            Subject.user_id == current_user.id,
            Topic.id.in_(payload.topic_ids),
        )
        .all()
    )
    if len(topics) != len(payload.topic_ids):
        raise HTTPException(status_code=404, detail="One or more topics were not found")
    subject_ids = {subject.id for subject in subjects}
    if any(topic.subject_id not in subject_ids for topic in topics):
        raise HTTPException(status_code=422, detail="Every selected topic must belong to a selected subject")

    selected_subjects = {subject.id: subject for subject in subjects}
    syllabus_lines = []
    for topic in topics:
        unit_name = topic.unit.name if topic.unit else "Unassigned unit"
        syllabus_lines.append(f"{selected_subjects[topic.subject_id].name} / {unit_name} / {topic.name}")

    event_datetime = datetime.combine(payload.event_date, payload.start_time or datetime.min.time())
    duration_minutes = None
    if not payload.all_day and payload.start_time and payload.end_time:
        start_minutes = payload.start_time.hour * 60 + payload.start_time.minute
        end_minutes = payload.end_time.hour * 60 + payload.end_time.minute
        duration_minutes = end_minutes - start_minutes

    exam = (
        db.query(Exam)
        .filter(Exam.user_id == current_user.id, Exam.calendar_event_id == calendar_event_id)
        .first()
    )
    if exam is None:
        exam = Exam(user_id=current_user.id, calendar_event_id=calendar_event_id)
        db.add(exam)

    exam.title = payload.title
    exam.exam_type = payload.event_type
    exam.exam_date = event_datetime
    exam.duration_minutes = duration_minutes
    exam.subject = ", ".join(subject.name for subject in subjects)
    exam.syllabus_coverage = "\n".join(syllabus_lines)
    exam.subjects = subjects
    exam.topics = topics
    _commit_or_conflict(db, "This calendar event already has an exam configuration")
    db.refresh(exam)
    return _exam_response(exam)


@router.delete(
    "/calendar-events/{calendar_event_id}/exam-configuration",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_exam_configuration(
    calendar_event_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exam = (
        db.query(Exam)
        .filter(Exam.user_id == current_user.id, Exam.calendar_event_id == calendar_event_id)
        .first()
    )
    if exam is not None:
        db.delete(exam)
        db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
