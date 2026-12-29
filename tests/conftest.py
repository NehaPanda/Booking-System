import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.core.dependencies import get_current_user, get_db
from backend.db.database import Base
from backend.main import app
import backend.models  # noqa: F401
from backend.models.event import Event
from backend.models.user import User


@pytest.fixture()
def test_env():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    attendee = User(name="Attendee", email="attendee@example.com", hashed_password="x", role="attendee")
    other = User(name="Other", email="other@example.com", hashed_password="x", role="attendee")
    organizer = User(name="Organizer", email="org@example.com", hashed_password="x", role="organizer")
    db.add_all([attendee, other, organizer])
    db.commit()
    for u in (attendee, other, organizer):
        db.refresh(u)

    event = Event(
        title="FastAPI Meetup",
        venue="Hyderabad Tech Hub",
        total_seats=2,
        available_seats=2,
        organizer_id=organizer.id,
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    state = {"user": attendee}

    def override_db():
        yield db

    def override_user():
        return state["user"]

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_user

    client = TestClient(app)
    try:
        yield {
            "client": client,
            "db": db,
            "state": state,
            "attendee": attendee,
            "other": other,
            "organizer": organizer,
            "event": event,
        }
    finally:
        app.dependency_overrides.clear()
        db.close()