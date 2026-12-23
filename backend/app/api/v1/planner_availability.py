from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.models.planner import StudyAvailabilityPreferences
from app.models.user import User
from app.schemas.planner_availability import (
    StudyAvailabilityPreferencesInput,
    StudyAvailabilityPreferencesResponse,
)


router = APIRouter()


@router.get(
    "/availability",
    response_model=StudyAvailabilityPreferencesResponse | None,
)
def get_availability_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(StudyAvailabilityPreferences)
        .filter(StudyAvailabilityPreferences.user_id == current_user.id)
        .first()
    )


@router.put(
    "/availability",
    response_model=StudyAvailabilityPreferencesResponse,
)
def save_availability_preferences(
    payload: StudyAvailabilityPreferencesInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    preferences = (
        db.query(StudyAvailabilityPreferences)
        .filter(StudyAvailabilityPreferences.user_id == current_user.id)
        .first()
    )
    values = payload.model_dump(mode="json")
    if preferences is None:
        preferences = StudyAvailabilityPreferences(user_id=UUID(str(current_user.id)), **values)
        db.add(preferences)
    else:
        for field, value in values.items():
            setattr(preferences, field, value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Availability preferences could not be saved") from exc

    db.refresh(preferences)
    return preferences
