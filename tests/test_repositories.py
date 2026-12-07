
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from database.models import (
    User,
    Event,
    Photo,
    FaceEmbedding,
    GuestSession
)

from database.repositories.user_repository import (
    create_user,
    get_user_by_id,
    get_user_by_email,
    get_all_users,
    update_user,
    delete_user
)

from database.repositories.event_repository import (
    create_event,
    get_event_by_id,
    get_event_by_public_code,
    get_events_by_owner,
    get_all_events,
    update_event,
    delete_event
)

from database.repositories.photo_repository import (
    create_photo,
    get_photo_by_id,
    get_photos_by_event,
    get_photos_by_status,
    update_photo_status,
    delete_photo
)

from database.repositories.face_embedding_repository import (
    create_face_embedding,
    get_embedding_by_id,
    get_embeddings_by_photo,
    get_embeddings_by_event,
    delete_embeddings_by_photo,
    delete_embedding
)

from database.repositories.guest_session_repository import (
    create_guest_session,
    get_guest_session_by_id,
    get_guest_sessions_by_event,
    get_guest_sessions_by_status,
    update_guest_session_status,
    delete_guest_session
)


def test_all_repository_operations():

    # Create an isolated in-memory database
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=test_engine)

    TestingSession = sessionmaker(bind=test_engine)
    db = TestingSession()

    try:
        # 1. USER REPOSITORY
        user = create_user(
            db,
            name="Test Photographer",
            email="test@example.com",
            password_hash="dummy_hash"
        )

        assert user.id is not None
        assert get_user_by_id(db, user.id).email == "test@example.com"
        assert get_user_by_email(db, "test@example.com") is not None
        assert len(get_all_users(db)) == 1

        updated_user = update_user(
            db,
            user.id,
            name="Updated Photographer"
        )

        assert updated_user.name == "Updated Photographer"

        # 2. EVENT REPOSITORY
        event = create_event(
            db,
            owner_id=user.id,
            event_name="Test Wedding",
            public_code="TEST123"
        )

        assert event.id is not None
        assert get_event_by_id(db, event.id) is not None
        assert get_event_by_public_code(db, "TEST123") is not None
        assert len(get_events_by_owner(db, user.id)) == 1
        assert len(get_all_events(db)) == 1

        updated_event = update_event(
            db,
            event.id,
            event_name="Updated Wedding"
        )

        assert updated_event.event_name == "Updated Wedding"

        # 3. PHOTO REPOSITORY
        photo = create_photo(
            db,
            event_id=event.id,
            original_filename="wedding.jpg",
            storage_path="storage/events/test/wedding.jpg",
            file_size=1024
        )

        assert photo.id is not None
        assert get_photo_by_id(db, photo.id) is not None
        assert len(get_photos_by_event(db, event.id)) == 1

        updated_photo = update_photo_status(
            db,
            photo.id,
            "completed"
        )

        assert updated_photo.processing_status == "completed"
        assert len(get_photos_by_status(db, "completed")) == 1

        # 4. FACE EMBEDDING REPOSITORY
        embedding = create_face_embedding(
            db,
            photo_id=photo.id,
            face_index=0,
            model_name="ArcFace",
            embedding_json="[0.1, 0.2, 0.3]"
        )

        assert embedding.id is not None
        assert get_embedding_by_id(db, embedding.id) is not None
        assert len(get_embeddings_by_photo(db, photo.id)) == 1
        assert len(get_embeddings_by_event(db, event.id)) == 1

        # 5. GUEST SESSION REPOSITORY
        guest = create_guest_session(
            db,
            event_id=event.id
        )

        assert guest.id is not None
        assert get_guest_session_by_id(db, guest.id) is not None
        assert len(get_guest_sessions_by_event(db, event.id)) == 1
        assert len(get_guest_sessions_by_status(db, "created")) == 1

        updated_guest = update_guest_session_status(
            db,
            guest.id,
            "completed"
        )

        assert updated_guest.status == "completed"

        # 6. DELETE OPERATIONS
        assert delete_guest_session(db, guest.id) is True
        assert delete_embedding(db, embedding.id) is True
        assert delete_photo(db, photo.id) is True
        assert delete_event(db, event.id) is True
        assert delete_user(db, user.id) is True

    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()
