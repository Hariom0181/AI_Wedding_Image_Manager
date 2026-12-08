
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from database.models import (
    User,
    Event,
    Photo,
    GuestSession
)

from database.repositories.guest_session_match_repository import (
    create_guest_session_match,
    get_matches_by_guest_session,
    delete_matches_by_guest_session
)


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False
    )

    session = TestingSessionLocal()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def create_test_records(db):
    user = User(
        name="Test Photographer",
        email="photographer@example.com",
        password_hash="test-password",
        role="photographer"
    )

    db.add(user)
    db.flush()

    event = Event(
        owner_id=user.id,
        event_name="Test Wedding",
        public_code="TEST12345678",
        gallery_status="ready"
    )

    db.add(event)
    db.flush()

    photo1 = Photo(
        event_id=event.id,
        original_filename="photo1.jpg",
        storage_path="storage/photo1.jpg",
        file_size=1000,
        processing_status="completed"
    )

    photo2 = Photo(
        event_id=event.id,
        original_filename="photo2.jpg",
        storage_path="storage/photo2.jpg",
        file_size=2000,
        processing_status="completed"
    )

    db.add_all([photo1, photo2])
    db.flush()

    guest_session = GuestSession(
        event_id=event.id,
        access_token_hash="test-token-hash",
        status="completed"
    )

    db.add(guest_session)
    db.commit()

    return guest_session, photo1, photo2


def test_create_guest_session_match(db):
    guest_session, photo1, _ = create_test_records(db)

    match = create_guest_session_match(
        db,
        guest_session.id,
        photo1.id,
        0.85
    )

    assert match.id is not None
    assert match.guest_session_id == guest_session.id
    assert match.photo_id == photo1.id
    assert match.similarity == pytest.approx(0.85)


def test_get_matches_by_guest_session(db):
    guest_session, photo1, photo2 = create_test_records(db)

    create_guest_session_match(
        db, guest_session.id, photo1.id, 0.75
    )

    create_guest_session_match(
        db, guest_session.id, photo2.id, 0.90
    )

    matches = get_matches_by_guest_session(
        db,
        guest_session.id
    )

    assert len(matches) == 2
    assert matches[0].similarity == pytest.approx(0.90)
    assert matches[1].similarity == pytest.approx(0.75)


def test_delete_matches_by_guest_session(db):
    guest_session, photo1, photo2 = create_test_records(db)

    create_guest_session_match(
        db, guest_session.id, photo1.id, 0.80
    )

    create_guest_session_match(
        db, guest_session.id, photo2.id, 0.85
    )

    deleted_count = delete_matches_by_guest_session(
        db,
        guest_session.id
    )

    assert deleted_count == 2

    remaining = get_matches_by_guest_session(
        db,
        guest_session.id
    )

    assert remaining == []
