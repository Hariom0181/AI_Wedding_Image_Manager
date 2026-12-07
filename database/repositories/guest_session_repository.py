
from sqlalchemy.orm import Session
from database.models import GuestSession


def create_guest_session(
    db: Session,
    event_id: int,
    selfie_temp_path: str = None,
    expires_at=None
):
    session = GuestSession(
        event_id=event_id,
        selfie_temp_path=selfie_temp_path,
        expires_at=expires_at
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
