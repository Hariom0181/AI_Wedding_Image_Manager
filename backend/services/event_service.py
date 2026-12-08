
import secrets

from sqlalchemy.orm import Session

from database.repositories.event_repository import (
    create_event as repo_create_event,
    get_event_by_id as repo_get_event_by_id,
    get_event_by_public_code as repo_get_event_by_public_code,
    get_events_by_owner as repo_get_events_by_owner,
    get_all_events as repo_get_all_events,
    update_event as repo_update_event,
    delete_event as repo_delete_event
)

from database.repositories.user_repository import get_user_by_id
from database.repositories.photo_repository import get_photos_by_event

def create_event(
    db: Session,
    owner_id: int,
    event_name: str,
    event_date=None
):
    event_name = event_name.strip()

    if not event_name:
        raise ValueError("Event name cannot be empty.")

    # Verify that the photographer exists
    owner = get_user_by_id(db, owner_id)

    if not owner:
        raise ValueError("Photographer does not exist.")

    # Generate a unique public event code
    while True:
        public_code = secrets.token_urlsafe(9)

        existing_event = repo_get_event_by_public_code(
            db, public_code
        )

        if not existing_event:
            break

    return repo_create_event(
        db=db,
        owner_id=owner_id,
        event_name=event_name,
        public_code=public_code,
        event_date=event_date
    )


def get_event(db: Session, event_id: int):
    return repo_get_event_by_id(db, event_id)


def get_event_by_public_code(db: Session, public_code: str):
    return repo_get_event_by_public_code(db, public_code)


def get_events_by_owner(db: Session, owner_id: int):
    return repo_get_events_by_owner(db, owner_id)


def get_all_events(db: Session):
    return repo_get_all_events(db)


def update_event(db: Session, event_id: int, **updates):
    event = repo_get_event_by_id(db, event_id)

    if not event:
        return None

    if "event_name" in updates:
        event_name = updates["event_name"].strip()

        if not event_name:
            raise ValueError("Event name cannot be empty.")

        updates["event_name"] = event_name

    return repo_update_event(db, event_id, **updates)


def delete_event(db: Session, event_id: int):
    event = repo_get_event_by_id(db, event_id)

    if not event:
        return False

    # Prevent deletion when related records exist
    if event.photos or event.guest_sessions:
        raise ValueError(
            "Cannot delete an event containing photos or guest sessions."
        )

    return repo_delete_event(db, event_id)



def refresh_event_gallery_status(db: Session, event_id: int):
    """
    Recalculate and update the overall gallery status
    using the processing statuses of all event photos.
    """

    photos = get_photos_by_event(db, event_id)

    if not photos:
        gallery_status = "created"

    else:
        photo_statuses = [
            photo.processing_status for photo in photos
        ]

        if any(
            status in {"pending", "processing"}
            for status in photo_statuses
        ):
            gallery_status = "processing"

        elif "failed" in photo_statuses:
            gallery_status = "failed"

        elif all(
            status == "completed"
            for status in photo_statuses
        ):
            gallery_status = "ready"

        else:
            # Unknown status: do not mark the gallery ready.
            gallery_status = "processing"

    return update_event(
        db,
        event_id,
        gallery_status=gallery_status
    )
