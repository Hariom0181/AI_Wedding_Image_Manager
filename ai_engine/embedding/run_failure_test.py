
from database.connection import SessionLocal
from database.repositories.face_embedding_repository import (
    get_embeddings_by_photo
)
from backend.services.photo_service import get_photo
from backend.services.ai_processing_service import AIProcessingService


PHOTO_ID = 2


class FailingEmbedder:

    def generate_embeddings(self, image_path):
        raise RuntimeError("Simulated AI embedding failure")


def run_failure_test():

    db = SessionLocal()

    original_status = None

    try:
        # Step 1: Retrieve the existing photo
        photo = get_photo(db=db, photo_id=PHOTO_ID)

        if photo is None:
            raise ValueError("Test photo does not exist.")

        original_status = photo.processing_status

        # Step 2: Record existing embeddings
        old_embeddings = get_embeddings_by_photo(
            db=db,
            photo_id=PHOTO_ID
        )

        old_embedding_ids = sorted(
            item.id for item in old_embeddings
        )

        print("Embeddings before failure:", len(old_embeddings))

        # Step 3: Run processing with a failing mock embedder
        processor = AIProcessingService(
            embedder=FailingEmbedder()
        )

        try:
            processor.process_photo(
                db=db,
                photo_id=PHOTO_ID
            )
        except RuntimeError as error:
            print("\nExpected processing error:")
            print(error)
        else:
            raise AssertionError(
                "Expected AI processing to fail."
            )

        # Step 4: Verify database state
        photo = get_photo(db=db, photo_id=PHOTO_ID)

        new_embeddings = get_embeddings_by_photo(
            db=db,
            photo_id=PHOTO_ID
        )

        new_embedding_ids = sorted(
            item.id for item in new_embeddings
        )

        print("\nFAILURE VERIFICATION")
        print("Processing status:", photo.processing_status)
        print("Embeddings after failure:", len(new_embeddings))
        print("Previous embedding IDs preserved:",
              old_embedding_ids == new_embedding_ids)

        assert photo.processing_status == "failed"
        assert old_embedding_ids == new_embedding_ids

        print("\nSUCCESS!")
        print("Failure handling works correctly.")

    finally:
        # Restore the original photo status.
        # Existing embeddings are not modified.
        if original_status is not None:
            photo = get_photo(db=db, photo_id=PHOTO_ID)

            if photo is not None:
                photo.processing_status = original_status
                db.commit()

        db.close()


if __name__ == "__main__":
    run_failure_test()
