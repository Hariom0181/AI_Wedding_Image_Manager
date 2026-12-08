
import json

from sqlalchemy.orm import Session

from ai_engine.embedding.face_embedder import FaceEmbedder
from ai_engine.matching.face_matcher import FaceMatcher

from database.repositories.event_repository import get_event_by_id
from database.repositories.face_embedding_repository import (
    get_embeddings_by_event,
)


class GuestMatchingService:

    def __init__(self, embedder=None, matcher=None):
        self.embedder = embedder or FaceEmbedder()
        self.matcher = matcher or FaceMatcher()

    def find_matching_photos(
        self,
        db: Session,
        event_id: int,
        selfie_path: str,
        threshold: float = 0.4447
    ):
        """
        Find wedding photographs matching a guest's selfie.

        Returns unique matching photo IDs and their
        highest face similarity scores.
        """

        if not -1.0 <= threshold <= 1.0:
            raise ValueError("Threshold must be between -1 and 1.")

        # 1. Verify event exists.
        event = get_event_by_id(db, event_id)

        if not event:
            raise ValueError("Event not found.")

        # 2. Ensure the gallery is ready.
        if event.gallery_status != "ready":
            raise ValueError(
                "Event gallery is not ready for guest searching."
            )

        # 3. Generate embedding from guest selfie.
        selfie_faces = self.embedder.generate_embeddings(selfie_path)

        if len(selfie_faces) == 0:
            raise ValueError("No face detected in the selfie.")

        if len(selfie_faces) > 1:
            raise ValueError(
                "Multiple faces detected. Please upload a selfie "
                "containing only one face."
            )

        selfie_embedding = selfie_faces[0]["embedding"]

        # 4. Retrieve embeddings belonging to this event.
        stored_embeddings = get_embeddings_by_event(db, event_id)

        # 5. Compare selfie against every stored face.
        best_scores = {}

        for stored in stored_embeddings:

            try:
                stored_embedding = json.loads(
                    stored.embedding_json
                )
            except (json.JSONDecodeError, TypeError) as exc:
                raise ValueError(
                    f"Invalid stored embedding: {stored.id}"
                ) from exc

            result = self.matcher.is_match(
                selfie_embedding,
                stored_embedding,
                threshold
            )

            if result["is_match"]:
                photo_id = stored.photo_id
                similarity = result["similarity"]

                # Keep only the highest score for each photo.
                if (
                    photo_id not in best_scores
                    or similarity > best_scores[photo_id]
                ):
                    best_scores[photo_id] = similarity

        # 6. Prepare unique matching photographs.
        matches = [
            {
                "photo_id": photo_id,
                "similarity": similarity
            }
            for photo_id, similarity in best_scores.items()
        ]

        matches.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        # 7. Return matching results.
        return {
            "event_id": event_id,
            "total_embeddings_searched": len(stored_embeddings),
            "total_matching_photos": len(matches),
            "matches": matches
        }
