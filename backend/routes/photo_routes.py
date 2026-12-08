
import shutil
import uuid
from pathlib import Path

from backend.schemas.photo_schema import PhotoStatusUpdate
from backend.services.photo_service import update_photo_status

from pathlib import Path
from backend.services.photo_service import delete_photo


from fastapi import UploadFile, File
from PIL import Image

from backend.services.photo_service import create_photo

from fastapi import APIRouter, Depends, HTTPException, status ,   BackgroundTasks
from sqlalchemy.orm import Session

from database.connection import get_db
from backend.dependencies.auth import get_current_user

from backend.schemas.photo_schema import PhotoResponse

from backend.services.photo_service import get_photos_by_event
from backend.services.event_service import get_event
from backend.services.photo_service import get_photo
from backend.services.ai_processing_service import (
    process_photo_in_background
)

router = APIRouter(
    prefix="/photos",
    tags=["Photos"]
)


@router.get(
    "/event/{event_id}",
    response_model=list[PhotoResponse],
    status_code=status.HTTP_200_OK
)
def get_event_photos(
    event_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    event = get_event(
        db=db,
        event_id=event_id
    )

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found."
        )

    if event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access these photos."
        )

    photos = get_photos_by_event(
        db=db,
        event_id=event_id
    )

    return photos


@router.get(
    "/{photo_id}",
    response_model=PhotoResponse,
    status_code=status.HTTP_200_OK
)
def get_photo_details(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    photo = get_photo(
        db=db,
        photo_id=photo_id
    )

    if photo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found."
        )

    event = get_event(
        db=db,
        event_id=photo.event_id
    )

    if event is None or event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this photo."
        )

    return photo



@router.post(
    "/event/{event_id}/upload",
    response_model=PhotoResponse,
    status_code=status.HTTP_201_CREATED
)
def upload_event_photo(
    event_id: int,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Verify event exists
    event = get_event(db=db, event_id=event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found."
        )

    # Verify event ownership
    if event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to upload photos."
        )

    # Validate file extension
    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}

    original_filename = file.filename or ""
    extension = Path(original_filename).suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format."
        )

    # Validate actual image content
    try:
        image = Image.open(file.file)
        image.verify()
        file.file.seek(0)

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid image file."
        )

    # Generate a unique filename
    unique_filename = f"{uuid.uuid4().hex}{extension}"

    # Create event storage directory
    storage_directory = Path("storage/events") / str(event_id)
    storage_directory.mkdir(parents=True, exist_ok=True)

    storage_path = storage_directory / unique_filename

    try:
        # Save image
        with storage_path.open("wb") as destination:
            shutil.copyfileobj(file.file, destination)

        file_size = storage_path.stat().st_size

        # Save photo metadata in database
        new_photo = create_photo(
            db=db,
            event_id=event_id,
            original_filename=original_filename,
            storage_path=str(storage_path),
            file_size=file_size
        )
        background_tasks.add_task(
            process_photo_in_background,
            new_photo.id
        )

        return new_photo

    except Exception:
        storage_path.unlink(missing_ok=True)
        raise

    finally:
        file.file.close()



@router.patch(
    "/{photo_id}/status",
    response_model=PhotoResponse,
    status_code=status.HTTP_200_OK
)
def change_photo_status(
    photo_id: int,
    status_data: PhotoStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    photo = get_photo(
        db=db,
        photo_id=photo_id
    )

    if photo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found."
        )

    event = get_event(
        db=db,
        event_id=photo.event_id
    )

    if event is None or event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this photo."
        )

    try:
        updated_photo = update_photo_status(
            db=db,
            photo_id=photo_id,
            status=status_data.processing_status
        )

        return updated_photo

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.delete(
    "/{photo_id}",
    status_code=status.HTTP_200_OK
)
def remove_photo(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    photo = get_photo(db=db, photo_id=photo_id)

    if photo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found."
        )

    event = get_event(db=db, event_id=photo.event_id)

    if event is None or event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this photo."
        )

    storage_path = Path(photo.storage_path)

    try:
        deleted = delete_photo(db=db, photo_id=photo_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Photo could not be deleted."
            )

        storage_path.unlink(missing_ok=True)

        return {
            "message": "Photo deleted successfully.",
            "photo_id": photo_id
        }

    except Exception:
        db.rollback()
        raise
