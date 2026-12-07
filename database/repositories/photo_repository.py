
from sqlalchemy.orm import Session
from database.models import Photo


def create_photo(
    db: Session,
    event_id: int,
    original_filename: str,
    storage_path: str,
    file_size: int = None
):
    photo = Photo(
        event_id=event_id,
        original_filename=original_filename,
        storage_path=storage_path,
        file_size=file_size
    )

    db.add(photo)
    db.commit()
    db.refresh(photo)

    return photo


def get_photo_by_id(db: Session, photo_id: int):
    return db.query(Photo).filter(Photo.id == photo_id).first()


def get_photos_by_event(db: Session, event_id: int):
    return db.query(Photo).filter(
        Photo.event_id == event_id
    ).all()


def get_photos_by_status(db: Session, status: str):
    return db.query(Photo).filter(
        Photo.processing_status == status
    ).all()


def update_photo_status(db: Session, photo_id: int, status: str):
    photo = get_photo_by_id(db, photo_id)

    if not photo:
        return None

    photo.processing_status = status

    db.commit()
    db.refresh(photo)

    return photo


def delete_photo(db: Session, photo_id: int):
    photo = get_photo_by_id(db, photo_id)

    if not photo:
        return False

    db.delete(photo)
    db.commit()

    return True

