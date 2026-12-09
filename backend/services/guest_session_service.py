
from sqlalchemy.orm import Session

from datetime import datetime, timezone
from pathlib import Path

from database.repositories.guest_session_repository import (
    create_guest_session as repo_create_guest_session,
    get_guest_session_by_id as repo_get_guest_session_by_id,
    get_guest_sessions_by_event as repo_get_guest_sessions_by_event,
    get_guest_sessions_by_status as repo_get_guest_sessions_by_status,
    update_guest_session_status as repo_update_guest_session_status,
    delete_guest_session as repo_delete_guest_session ,
    get_guest_session_by_token_hash,
    update_guest_session_selfie_path,
    update_guest_session_failure_reason,
)

from database.repositories.event_repository import get_event_by_id

import secrets
import hashlib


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
    event = get_event_by_id(db, event_id)

    if not event:
        raise ValueError("Event does not exist.")

    # Generate a secure random access token
    access_token = secrets.token_urlsafe(32)

    # Store only its SHA-256 hash
    access_token_hash = hashlib.sha256(
        access_token.encode()
    ).hexdigest()

    session = repo_create_guest_session(
        db=db,
        event_id=event_id,
        selfie_temp_path=selfie_temp_path,
        expires_at=expires_at,
        access_token_hash=access_token_hash
    )

    # Return session and original token
    return session, access_token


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
    session = repo_get_guest_session_by_id(
        db=db,
        session_id=session_id
    )

    if session is None:
        return False

    selfie_path = (
        Path(session.selfie_temp_path)
        if session.selfie_temp_path
        else None
    )

    # Delete the database record first.
    deleted = repo_delete_guest_session(
        db=db,
        session_id=session_id
    )

    if not deleted:
        return False

    # Delete the selfie only if it is inside storage/selfies.
    if selfie_path is not None:
        project_root = Path(__file__).resolve().parents[2]
        selfie_directory = (project_root / "storage" / "selfies").resolve()

        try:
            resolved_path = selfie_path.resolve()

            if resolved_path.is_relative_to(selfie_directory):
                resolved_path.unlink(missing_ok=True)

        except OSError:
            # Database deletion succeeded; an orphaned file
            # can be cleaned up separately.
            pass

    return True





def authenticate_guest_session(db: Session, access_token: str):
    if not access_token:
        return None

    access_token_hash = hashlib.sha256(
        access_token.encode()
    ).hexdigest()

    session = get_guest_session_by_token_hash(
        db=db,
        access_token_hash=access_token_hash
    )

    if session is None:
        return None

    if session.status == "expired":
        return None

    if session.expires_at is not None:
        expiry = session.expires_at

        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)

        if datetime.now(timezone.utc) >= expiry:
            repo_update_guest_session_status(
                db=db,
                session_id=session.id,
                status="expired"
            )
            return None

    return session



def save_guest_selfie_path(
    db: Session,
    session_id: int,
    selfie_temp_path: str
):
    return update_guest_session_selfie_path(
        db=db,
        session_id=session_id,
        selfie_temp_path=selfie_temp_path
        )
def save_guest_session_failure_reason(
    db: Session,
    session_id: int,
    failure_reason: str | None,
):
    return update_guest_session_failure_reason(
        db=db,
        session_id=session_id,
        failure_reason=failure_reason,
    )