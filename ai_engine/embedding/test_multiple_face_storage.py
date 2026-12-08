
import json
from pathlib import Path

from database.connection import SessionLocal
from database.repositories.photo_repository import get_photos_by_event
from database.repositories.face_embedding_repository import (
    get_embeddings_by_photo
)

from backend.services.photo_service import create_photo
from backend.services.ai_processing_service import AIProcessingService


BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_PATH = (
    BASE_DIR
    / "storage"
    / "events"
    / "1"
    / "validation"
    / "multiple_faces"
    / "group_photo.jpg"
)

EVENT_ID = 1
MODEL_NAME = "buffalo_l"


def test_multiple_face_storage():

    db = SessionLocal()

    try:
        # Step 1: Verify image exists
        if not IMAGE_PATH.is_file():
            raise FileNotFoundError(IMAGE_PATH)

        # Step 2: Find an existing photo record or create one
        storage_path = IMAGE_PATH.relative_to(BASE_DIR).as_posix()

        existing_photos = get_photos_by_event(db, EVENT_ID)

        photo = next(
            (
                item for item in existing_photos
                if item.storage_path.replace("\\", "/") == storage_path
            ),
            None
        )

        if photo is None:
            photo = create_photo(
                db=db,
                event_id=EVENT_ID,
                original_filename=IMAGE_PATH.name,
                storage_path=storage_path,
                file_size=IMAGE_PATH.stat().st_size
            )

        photo_id = photo.id

        print("Photo ID:", photo_id)

        # Step 3: Process the photograph
        processor = AIProcessingService()

        result = processor.process_photo(
            db=db,
            photo_id=photo_id
        )

        print("\nPROCESSING RESULT")
        print(result)

        # Step 4: Retrieve stored embeddings
        embeddings = get_embeddings_by_photo(
            db=db,
            photo_id=photo_id
        )

        print("\nDATABASE VERIFICATION")
        print("Photo ID:", photo_id)
        print("Processing status:", photo.processing_status)
        print("Total stored embeddings:", len(embeddings))

        # Step 5: Validate every embedding
        for embedding_record in embeddings:
            vector = json.loads(embedding_record.embedding_json)

            print(
                f"Face index: {embedding_record.face_index} | "
                f"Dimensions: {len(vector)} | "
                f"Model: {embedding_record.model_name}"
            )

            assert len(vector) == 512
            assert embedding_record.model_name == MODEL_NAME

        # Step 6: Final checks
        face_indexes = [
            item.face_index for item in embeddings
        ]

        assert len(embeddings) == 10
        assert sorted(face_indexes) == list(range(10))
        assert photo.processing_status == "completed"

        print("\nSUCCESS!")
        print("All 10 face embeddings stored correctly.")

    finally:
        db.close()


if __name__ == "__main__":
    test_multiple_face_storage()
