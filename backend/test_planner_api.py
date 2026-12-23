from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.v1.planner import router
from app.core.security import get_current_user
from app.db.base import Base
from app.db.session import get_db
from app.models.subject import Subject
from app.models.user import User


def test_subject_topic_and_exam_configuration_lifecycle():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine)
    db = test_session()
    owner = User(
        id=uuid4(),
        email="planner-owner@example.com",
        hashed_password="test",
        full_name="Planner Owner",
    )
    other_user = User(
        id=uuid4(),
        email="planner-other@example.com",
        hashed_password="test",
        full_name="Other User",
    )
    db.add_all([owner, other_user])
    db.commit()

    other_subject = Subject(
        user_id=other_user.id,
        semester=3,
        name="Private Subject",
        code="PRV301",
        difficulty_level="medium",
    )
    db.add(other_subject)
    db.commit()

    def override_db():
        session = test_session()
        try:
            yield session
        finally:
            session.close()

    app = FastAPI()
    app.include_router(router, prefix="/planner")
    app.dependency_overrides[get_current_user] = lambda: owner
    app.dependency_overrides[get_db] = override_db

    try:
        with TestClient(app) as client:
            response = client.post(
                "/planner/subjects",
                json={
                    "name": "Algorithms",
                    "code": "cs301",
                    "semester": 3,
                    "credits": 4,
                    "difficulty_level": "hard",
                    "description": "Core algorithms",
                },
            )
            assert response.status_code == 201
            subject = response.json()
            subject_id = subject["id"]
            assert subject["code"] == "CS301"

            subjects = client.get("/planner/subjects?semester=3")
            assert subjects.status_code == 200
            assert [item["name"] for item in subjects.json()] == ["Algorithms"]
            assert client.put(f"/planner/subjects/{other_subject.id}", json={"name": "Changed"}).status_code == 404

            updated_subject = client.put(
                f"/planner/subjects/{subject_id}",
                json={"name": "Algorithm Design", "credits": 5},
            )
            assert updated_subject.status_code == 200
            assert updated_subject.json()["name"] == "Algorithm Design"
            assert updated_subject.json()["credits"] == 5

            unit_response = client.post(
                f"/planner/subjects/{subject_id}/units",
                json={"name": "Graph Algorithms"},
            )
            assert unit_response.status_code == 201
            unit_id = unit_response.json()["id"]
            topic_response = client.post(
                f"/planner/units/{unit_id}/topics",
                json={"name": "Shortest paths", "difficulty_level": "hard"},
            )
            assert topic_response.status_code == 201
            topic_id = topic_response.json()["id"]

            updated_topic = client.put(
                f"/planner/topics/{topic_id}",
                json={"status": "in_progress", "is_weak_area": True},
            )
            assert updated_topic.status_code == 200
            assert updated_topic.json()["status"] == "in_progress"
            assert updated_topic.json()["is_weak_area"] is True

            exam_response = client.put(
                "/planner/calendar-events/event-123/exam-configuration",
                json={
                    "title": "Algorithms Midterm",
                    "event_type": "internal_exam",
                    "event_date": "2027-01-15",
                    "start_time": "09:00",
                    "end_time": "11:00",
                    "all_day": False,
                    "subject_ids": [subject_id],
                    "topic_ids": [topic_id],
                },
            )
            assert exam_response.status_code == 200
            assert exam_response.json()["calendar_event_id"] == "event-123"
            assert exam_response.json()["topic_ids"] == [topic_id]
            assert client.get("/planner/exam-configurations").json()[0]["subject_ids"] == [subject_id]

            assert client.delete(f"/planner/topics/{topic_id}").status_code == 409
            assert client.delete(f"/planner/subjects/{subject_id}").status_code == 409
            assert client.delete(
                "/planner/calendar-events/event-123/exam-configuration",
            ).status_code == 204
            assert client.delete(f"/planner/topics/{topic_id}").status_code == 204
            assert client.delete(f"/planner/units/{unit_id}").status_code == 204
            assert client.delete(f"/planner/subjects/{subject_id}").status_code == 204
    finally:
        app.dependency_overrides.clear()
        db.close()
        engine.dispose()
