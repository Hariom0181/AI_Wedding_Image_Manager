import logging
from threading import Lock

from database.connection import SessionLocal
from pathlib import Path

from sqlalchemy.orm import Session

from ai_engine.embedding.face_embedder import FaceEmbedder
from backend.services.event_service import refresh_event_gallery_status

from backend.services.photo_service import get_photo

from backend.services.face_embedding_service import (
    create_face_embedding,
    delete_embeddings_by_photo
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_NAME = "buffalo_l"


class AIProcessingService:

    def __init__(self, embedder=None):
        self.embedder = embedder or FaceEmbedder()

    
    def process_photo(self, db: Session, photo_id: int):

        # Step 1: Retrieve photo
        photo = get_photo(db=db, photo_id=photo_id)

        if photo is None:
            raise ValueError("Photo does not exist.")

        event_id = photo.event_id

        try:
            # Step 2: Mark photo as processing
            photo.processing_status = "processing"
            db.commit()

            # Refresh event gallery status
            try:
                refresh_event_gallery_status(
                    db=db,
                    event_id=event_id
                )
            except Exception:
                logger.exception(
                    "Could not refresh gallery status for event ID %s",
                    event_id
                )

            # Step 3: Resolve image path
            image_path = Path(photo.storage_path)

            if not image_path.is_absolute():
                image_path = PROJECT_ROOT / image_path

            if not image_path.is_file():
                raise FileNotFoundError(
                    f"Photo file not found: {image_path}"
                )

            # Step 4: Generate face embeddings
            results = self.embedder.generate_embeddings(
                image_path
            )

            # Step 5: Remove previous embeddings without committing
            delete_embeddings_by_photo(
                db=db,
                photo_id=photo_id,
                commit=False
            )

            # Step 6: Save newly generated embeddings
            for result in results:
                create_face_embedding(
                    db=db,
                    photo_id=photo_id,
                    face_index=result["face_index"],
                    model_name=MODEL_NAME,
                    embedding=result["embedding"],
                    commit=False
                )

            # Step 7: Mark processing as completed
            photo = get_photo(db=db, photo_id=photo_id)
            photo.processing_status = "completed"

            # Commit embeddings and completed status together
            db.commit()

            # Refresh event gallery status
            try:
                refresh_event_gallery_status(
                    db=db,
                    event_id=event_id
                )
            except Exception:
                logger.exception(
                    "Could not refresh gallery status for event ID %s",
                    event_id
                )

            return {
                "photo_id": photo_id,
                "faces_detected": len(results),
                "processing_status": "completed"
            }

        except Exception as error:

            # Roll back failed embedding changes
            db.rollback()

            # Mark photo as failed
            photo = get_photo(db=db, photo_id=photo_id)

            if photo is not None:
                photo.processing_status = "failed"
                db.commit()

            # Refresh event gallery status
            try:
                refresh_event_gallery_status(
                    db=db,
                    event_id=event_id
                )
            except Exception:
                logger.exception(
                    "Could not refresh gallery status for event ID %s",
                    event_id
                )

            raise RuntimeError(
                f"AI processing failed for photo {photo_id}: {error}"
            ) from error


# Background AI processing configuration

logger = logging.getLogger(__name__)

_background_processor = None
_background_processor_lock = Lock()


def process_photo_in_background(photo_id: int):
    """
    Process an uploaded photograph in the background.

    Creates and closes its own database session.
    Reuses the AI model instance across photo-processing tasks.
    """

    global _background_processor

    db = SessionLocal()

    try:
        # Initialize the AI processor only once.
        with _background_processor_lock:

            if _background_processor is None:
                _background_processor = AIProcessingService()

            result = _background_processor.process_photo(
                db=db,
                photo_id=photo_id
            )

        logger.info(
            "Background AI processing completed: %s",
            result
        )

    except Exception:
        logger.exception(
            "Background AI processing failed for photo ID %s",
            photo_id
        )

        # Handle failures that occur even before the
        # AIProcessingService can update the photo status.
        try:
            photo = get_photo(
                db=db,
                photo_id=photo_id
            )

            if photo is not None and photo.processing_status != "failed":
                photo.processing_status = "failed"
                db.commit()

        except Exception:
            db.rollback()

            logger.exception(
                "Could not update failed status for photo ID %s",
                photo_id
            )

    finally:
        db.close()
