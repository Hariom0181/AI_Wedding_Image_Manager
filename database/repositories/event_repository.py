
from sqlalchemy.orm import Session
from database.models import Event


def create_event(
    db: Session,
    owner_id: int,
    event_name: str,
    public_code: str,
    event_date=None
):
    event = Event(
        owner_id=owner_id,
        event_name=event_name,
        public_code=public_code,
        event_date=event_date
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return event


def get_event_by_id(db: Session, event_id: int):
    return db.query(Event).filter(Event.id == event_id).first()


def get_event_by_public_code(db: Session, public_code: str):
    return db.query(Event).filter(
        Event.public_code == public_code
    ).first()


def get_events_by_owner(db: Session, owner_id: int):
    return db.query(Event).filter(
        Event.owner_id == owner_id
    ).all()


def get_all_events(db: Session):
    return db.query(Event).all()


def update_event(db: Session, event_id: int, **updates):
    event = get_event_by_id(db, event_id)

    if not event:
        return None

    allowed_fields = {
        "event_name",
        "event_date",
        "gallery_status"
    }

    for field, value in updates.items():
        if field in allowed_fields:
            setattr(event, field, value)

    db.commit()
    db.refresh(event)

    return event


def delete_event(db: Session, event_id: int):
    event = get_event_by_id(db, event_id)

    if not event:
        return False

    db.delete(event)
    db.commit()

    return True
