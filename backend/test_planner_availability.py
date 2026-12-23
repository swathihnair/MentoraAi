from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.v1.planner_availability import router
from app.api.v1.router import api_router
from app.core.security import get_current_user
from app.db.base import Base
from app.db.session import get_db
from app.models.user import User


def test_availability_routes_are_registered_under_planner_api():
    app = FastAPI()
    app.include_router(api_router, prefix="/api/v1")
    paths = {route.path for route in app.routes if hasattr(route, "path")}

    assert "/api/v1/planner/availability" in paths


def test_availability_preferences_persist_per_user_and_validate_overlaps():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine)
    db = test_session()
    owner = User(id=uuid4(), email="availability-owner@example.com", hashed_password="test", full_name="Owner")
    other_user = User(id=uuid4(), email="availability-other@example.com", hashed_password="test", full_name="Other")
    db.add_all([owner, other_user])
    db.commit()
    active_user = {"user": owner}

    def override_db():
        session = test_session()
        try:
            yield session
        finally:
            session.close()

    app = FastAPI()
    app.include_router(router, prefix="/planner")
    app.dependency_overrides[get_current_user] = lambda: active_user["user"]
    app.dependency_overrides[get_db] = override_db

    days = [
        {
            "day": day,
            "enabled": day == "monday",
            "slots": [{"start_time": "09:00", "end_time": "15:00"}] if day == "monday" else [],
        }
        for day in ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
    ]
    payload = {
        "weekly_availability": days,
        "recurring_unavailable_periods": [],
        "max_daily_study_minutes": 240,
        "preferred_min_session_minutes": 30,
        "preferred_max_session_minutes": 120,
        "break_duration_minutes": 15,
        "max_continuous_study_minutes": 120,
        "preferred_study_periods": ["evening", "night"],
        "revision_days_before_exam": 5,
        "reserve_day_before_exam": True,
        "revision_sessions_per_topic": 2,
        "buffer_between_major_sessions": True,
    }

    try:
        with TestClient(app) as client:
            assert client.get("/planner/availability").json() is None
            saved = client.put("/planner/availability", json=payload)
            assert saved.status_code == 200
            assert saved.json()["max_daily_study_minutes"] == 240
            assert saved.json()["preferred_study_periods"] == ["evening", "night"]
            assert client.get("/planner/availability").json()["id"] == saved.json()["id"]

            active_user["user"] = other_user
            assert client.get("/planner/availability").json() is None
            assert client.put("/planner/availability", json=payload).status_code == 200
            active_user["user"] = owner
            assert client.get("/planner/availability").json()["id"] == saved.json()["id"]

            invalid_slots = [dict(day) for day in days]
            invalid_slots[0] = {
                **days[0],
                "slots": [
                    {"start_time": "09:00", "end_time": "12:00"},
                    {"start_time": "11:30", "end_time": "15:00"},
                ],
            }
            overlapping_availability = {**payload, "weekly_availability": invalid_slots}
            assert client.put("/planner/availability", json=overlapping_availability).status_code == 422

            over_capacity = {**payload, "max_daily_study_minutes": 361}
            assert client.put("/planner/availability", json=over_capacity).status_code == 422

            overlapping_commitments = {
                **payload,
                "recurring_unavailable_periods": [
                    {
                        "id": str(uuid4()),
                        "title": "College",
                        "day": "monday",
                        "start_time": "09:30",
                        "end_time": "11:00",
                    },
                    {
                        "id": str(uuid4()),
                        "title": "Travel",
                        "day": "monday",
                        "start_time": "10:30",
                        "end_time": "12:00",
                    },
                ],
            }
            assert client.put("/planner/availability", json=overlapping_commitments).status_code == 422
    finally:
        app.dependency_overrides.clear()
        db.close()
        engine.dispose()
