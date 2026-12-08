
from pathlib import Path

from sqlalchemy.orm import Session

from ai_engine.embedding.face_embedder import FaceEmbedder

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

        # Step 2: Resolve image path
        image_path = Path(photo.storage_path)

        if not image_path.is_absolute():
            image_path = PROJECT_ROOT / image_path

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Photo file not found: {image_path}"
            )

        # Step 3: Mark photo as processing
        photo.processing_status = "processing"
        db.commit()

        try:

            # Step 4: Generate face embeddings
            results = self.embedder.generate_embeddings(
                image_path
            )

            # Step 5: Start a database transaction
            # Remove previous embeddings without committing.
            delete_embeddings_by_photo(
                db=db,
                photo_id=photo_id,
                commit=False
            )

            # Step 6: Save all newly generated embeddings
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

            return {
                "photo_id": photo_id,
                "faces_detected": len(results),
                "processing_status": "completed"
            }

        except Exception as error:

            # Roll back all embedding changes
            db.rollback()

            # Mark photo as failed
            photo = get_photo(db=db, photo_id=photo_id)

            if photo is not None:
                photo.processing_status = "failed"
                db.commit()

            raise RuntimeError(
                f"AI processing failed for photo {photo_id}: {error}"
            ) from error
