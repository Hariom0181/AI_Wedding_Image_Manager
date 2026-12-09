
from sqlalchemy.orm import Session
from database.models import GuestSession



def create_guest_session(
    db: Session,
    event_id: int,
    selfie_temp_path: str = None,
    expires_at=None,
    access_token_hash: str = None
):
    session = GuestSession(
        event_id=event_id,
        selfie_temp_path=selfie_temp_path,
        expires_at=expires_at,
        access_token_hash=access_token_hash
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return session



def get_guest_session_by_id(db: Session, session_id: int):
    return db.query(GuestSession).filter(
        GuestSession.id == session_id
    ).first()


def get_guest_sessions_by_event(db: Session, event_id: int):
    return db.query(GuestSession).filter(
        GuestSession.event_id == event_id
    ).all()


def get_guest_sessions_by_status(db: Session, status: str):
    return db.query(GuestSession).filter(
        GuestSession.status == status
    ).all()


def update_guest_session_status(
    db: Session,
    session_id: int,
    status: str
):
    session = get_guest_session_by_id(db, session_id)

    if not session:
        return None

    session.status = status

    db.commit()
    db.refresh(session)

    return session


def delete_guest_session(db: Session, session_id: int):
    session = get_guest_session_by_id(db, session_id)

    if not session:
        return False

    db.delete(session)
    db.commit()

    return True

def get_guest_session_by_token_hash(
    db: Session,
    access_token_hash: str
):
    return db.query(GuestSession).filter(
        GuestSession.access_token_hash == access_token_hash
    ).first()


def update_guest_session_selfie_path(
    db: Session,
    session_id: int,
    selfie_temp_path: str
):
    session = get_guest_session_by_id(db, session_id)

    if session is None:
        return None

    session.selfie_temp_path = selfie_temp_path

    db.commit()
    db.refresh(session)

    return session

def update_guest_session_failure_reason(
    db: Session,
    session_id: int,
    failure_reason: str | None
):
    session = get_guest_session_by_id(db, session_id)

    if not session:
        return None

    session.failure_reason = failure_reason

    db.commit()
    db.refresh(session)

    return session