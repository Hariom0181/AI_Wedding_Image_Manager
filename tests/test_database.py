
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from database.models import User, Event, Photo, FaceEmbedding, GuestSession


def test_database_relationships():
    # Create an isolated in-memory test database
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=test_engine)

    TestingSession = sessionmaker(bind=test_engine)
    db = TestingSession()

    try:
        # Create photographer
        user = User(
            name="Test Photographer",
            email="test@example.com",
            password_hash="dummy_hash"
        )

        # Create wedding event
        event = Event(
            event_name="Test Wedding",
            public_code="TEST123",
            owner=user
        )

        # Create photo
        photo = Photo(
            original_filename="wedding.jpg",
            storage_path="storage/events/test/wedding.jpg",
            file_size=1024,
            event=event
        )

        # Create face embedding
        embedding = FaceEmbedding(
            face_index=0,
            model_name="ArcFace",
            embedding_json="[0.1, 0.2, 0.3]",
            photo=photo
        )

        # Create guest session
        guest = GuestSession(
            status="created",
            event=event
        )

        db.add_all([user, event, photo, embedding, guest])
        db.commit()

        # Verify relationships
        assert len(user.events) == 1
        assert len(event.photos) == 1
        assert len(photo.face_embeddings) == 1
        assert len(event.guest_sessions) == 1

    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()
