
from sqlalchemy.orm import Session

from database.repositories.photo_repository import (
    create_photo as repo_create_photo,
    get_photo_by_id as repo_get_photo_by_id,
    get_photos_by_event as repo_get_photos_by_event,
    get_photos_by_status as repo_get_photos_by_status,
    update_photo_status as repo_update_photo_status,
    delete_photo as repo_delete_photo
)

from database.repositories.event_repository import get_event_by_id


ALLOWED_STATUSES = {
    "pending",
    "processing",
    "completed",
    "failed"
}


def create_photo(
    db: Session,
    event_id: int,
    original_filename: str,
    storage_path: str,
    file_size: int = None
):
    # Validate event
    event = get_event_by_id(db, event_id)

    if not event:
        raise ValueError("Event does not exist.")

    # Validate filename
    original_filename = original_filename.strip()

    if not original_filename:
        raise ValueError("Filename cannot be empty.")

    # Validate file size
    if file_size is not None and file_size <= 0:
        raise ValueError("File size must be greater than zero.")

    return repo_create_photo(
        db=db,
        event_id=event_id,
        original_filename=original_filename,
        storage_path=storage_path,
        file_size=file_size
    )


def get_photo(db: Session, photo_id: int):
    return repo_get_photo_by_id(db, photo_id)


def get_photos_by_event(db: Session, event_id: int):
    return repo_get_photos_by_event(db, event_id)


def get_photos_by_status(db: Session, status: str):
    return repo_get_photos_by_status(db, status)


def update_photo_status(
    db: Session,
    photo_id: int,
    status: str
):
    if status not in ALLOWED_STATUSES:
        raise ValueError("Invalid photo processing status.")

    return repo_update_photo_status(db, photo_id, status)


def delete_photo(db: Session, photo_id: int):
    return repo_delete_photo(db, photo_id)
