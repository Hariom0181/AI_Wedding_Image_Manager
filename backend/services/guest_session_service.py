
from sqlalchemy.orm import Session

from database.repositories.guest_session_repository import (
    create_guest_session as repo_create_guest_session,
    get_guest_session_by_id as repo_get_guest_session_by_id,
    get_guest_sessions_by_event as repo_get_guest_sessions_by_event,
    get_guest_sessions_by_status as repo_get_guest_sessions_by_status,
    update_guest_session_status as repo_update_guest_session_status,
    delete_guest_session as repo_delete_guest_session
)

from database.repositories.event_repository import get_event_by_id


ALLOWED_STATUSES = {
    "created",
    "processing",
    "completed",
    "failed",
    "expired"
}


def create_guest_session(
    db: Session,
    event_id: int,
    selfie_temp_path: str = None,
    expires_at=None
):
    # Verify that the event exists
    event = get_event_by_id(db, event_id)

    if not event:
        raise ValueError("Event does not exist.")

    return repo_create_guest_session(
        db=db,
        event_id=event_id,
        selfie_temp_path=selfie_temp_path,
        expires_at=expires_at
    )


def get_guest_session(db: Session, session_id: int):
    return repo_get_guest_session_by_id(db, session_id)


def get_guest_sessions_by_event(db: Session, event_id: int):
    return repo_get_guest_sessions_by_event(db, event_id)


def get_guest_sessions_by_status(db: Session, status: str):
    return repo_get_guest_sessions_by_status(db, status)


def update_guest_session_status(
    db: Session,
    session_id: int,
    status: str
):
    if status not in ALLOWED_STATUSES:
        raise ValueError("Invalid guest session status.")

    return repo_update_guest_session_status(
        db,
        session_id,
        status
    )


def delete_guest_session(db: Session, session_id: int):
    return repo_delete_guest_session(db, session_id)
