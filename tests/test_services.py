
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base

from backend.services.user_service import (
    create_user,
    get_user,
    get_user_by_email,
    get_all_users,
    update_user,
    delete_user
)

from backend.services.event_service import (
    create_event,
    get_event,
    get_event_by_public_code,
    get_events_by_owner,
    get_all_events,
    update_event,
    delete_event
)

from backend.services.photo_service import (
    create_photo,
    get_photo,
    get_photos_by_event,
    get_photos_by_status,
    update_photo_status,
    delete_photo
)

from backend.services.face_embedding_service import (
    create_face_embedding,
    get_embedding,
    get_embeddings_by_photo,
    get_embeddings_by_event,
    get_embedding_vector,
    delete_embedding
)

from backend.services.guest_session_service import (
    create_guest_session,
    get_guest_session,
    get_guest_sessions_by_event,
    update_guest_session_status,
    delete_guest_session
)


@pytest.fixture
def db():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=test_engine)

    TestingSession = sessionmaker(bind=test_engine)
    session = TestingSession()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


def test_all_service_operations(db):

    # 1. USER SERVICE
    user = create_user(
        db,
        name="Test Photographer",
        email="TEST@example.com",
        password_hash="dummy_hash"
    )

    assert user.email == "test@example.com"
    assert get_user(db, user.id) is not None
    assert get_user_by_email(db, "TEST@example.com") is not None
    assert len(get_all_users(db)) == 1

    with pytest.raises(ValueError):
        create_user(
            db,
            name="Another Photographer",
            email="test@example.com",
            password_hash="dummy_hash"
        )

    updated_user = update_user(
        db,
        user.id,
        name="Updated Photographer"
    )

    assert updated_user.name == "Updated Photographer"

    # 2. EVENT SERVICE
    event = create_event(
        db,
        owner_id=user.id,
        event_name="Test Wedding"
    )

    assert event.id is not None
    assert event.public_code
    assert get_event(db, event.id) is not None
    assert get_event_by_public_code(db, event.public_code) is not None
    assert len(get_events_by_owner(db, user.id)) == 1
    assert len(get_all_events(db)) == 1

    updated_event = update_event(
        db,
        event.id,
        event_name="Updated Wedding"
    )

    assert updated_event.event_name == "Updated Wedding"

    # 3. PHOTO SERVICE
    photo = create_photo(
        db,
        event_id=event.id,
        original_filename="wedding.jpg",
        storage_path="storage/events/test/wedding.jpg",
        file_size=1024
    )

    assert photo.id is not None
    assert get_photo(db, photo.id) is not None
    assert len(get_photos_by_event(db, event.id)) == 1

    updated_photo = update_photo_status(
        db,
        photo.id,
        "completed"
    )

    assert updated_photo.processing_status == "completed"
    assert len(get_photos_by_status(db, "completed")) == 1

    with pytest.raises(ValueError):
        update_photo_status(db, photo.id, "invalid_status")

    # 4. FACE EMBEDDING SERVICE
    sample_embedding = [0.12, -0.45, 0.78, 0.31]

    embedding = create_face_embedding(
        db,
        photo_id=photo.id,
        face_index=0,
        model_name="ArcFace",
        embedding=sample_embedding
    )

    assert embedding.id is not None
    assert get_embedding(db, embedding.id) is not None
    assert len(get_embeddings_by_photo(db, photo.id)) == 1
    assert len(get_embeddings_by_event(db, event.id)) == 1

    assert get_embedding_vector(db, embedding.id) == sample_embedding

    # 5. GUEST SESSION SERVICE
    guest , guest_token = create_guest_session(
        db,
        event_id=event.id
    )

    assert guest.id is not None
    assert get_guest_session(db, guest.id) is not None
    assert len(get_guest_sessions_by_event(db, event.id)) == 1

    updated_guest = update_guest_session_status(
        db,
        guest.id,
        "completed"
    )

    assert updated_guest.status == "completed"

    # Event deletion must be blocked while records exist
    with pytest.raises(ValueError):
        delete_event(db, event.id)

    # 6. DELETE OPERATIONS
    assert delete_guest_session(db, guest.id) is True
    assert delete_embedding(db, embedding.id) is True
    assert delete_photo(db, photo.id) is True
    assert delete_event(db, event.id) is True
    assert delete_user(db, user.id) is True
