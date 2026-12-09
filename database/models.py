
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Float,
    Text,
    UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database.connection import Base
from datetime import datetime , timezone


# 1. User Model
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(30), nullable=False, default="photographer")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    events = relationship("Event", back_populates="owner")


# 2. Event Model
class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_name = Column(String(150), nullable=False)
    event_date = Column(DateTime, nullable=True)
    public_code = Column(String(100), unique=True, index=True, nullable=False)
    gallery_status = Column(String(30), nullable=False, default="created")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="events")
    photos = relationship("Photo", back_populates="event")
    guest_sessions = relationship("GuestSession", back_populates="event")


# 3. Photo Model
class Photo(Base):
    __tablename__ = "photos"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    original_filename = Column(String(255), nullable=False)
    storage_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=True)
    processing_status = Column(String(30), nullable=False, default="pending")
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    event = relationship("Event", back_populates="photos")
    face_embeddings = relationship(
        "FaceEmbedding",
        back_populates="photo",
        cascade="all, delete-orphan"
    )


# 4. Face Embedding Model
class FaceEmbedding(Base):
    __tablename__ = "face_embeddings"

    id = Column(Integer, primary_key=True, index=True)
    photo_id = Column(Integer, ForeignKey("photos.id"), nullable=False)
    face_index = Column(Integer, nullable=False)
    model_name = Column(String(100), nullable=False)
    embedding_json = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    photo = relationship("Photo", back_populates="face_embeddings")

    __table_args__ = (
        UniqueConstraint("photo_id", "face_index", name="uq_photo_face_index"),
    )


# 5. Guest Session Model
class GuestSession(Base):
    __tablename__ = "guest_sessions"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)

    access_token_hash = Column(
        String(64),
        unique=True,
        index=True,
        nullable=True
    )

    status = Column(String(30), nullable=False, default="created")
    selfie_temp_path = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=True)
    failure_reason = Column(String(500), nullable=True)

    event = relationship("Event", back_populates="guest_sessions")
    
class GuestSessionMatch(Base):

    __tablename__ = "guest_session_matches"

    __table_args__ = (
        UniqueConstraint(
            "guest_session_id",
            "photo_id",
            name="uq_guest_session_photo"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    guest_session_id = Column(
        Integer,
        ForeignKey("guest_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    photo_id = Column(
        Integer,
        ForeignKey("photos.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    similarity = Column(
        Float,
        nullable=False
    )

    created_at = Column(
    DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc),
    nullable=False
)