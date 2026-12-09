
from sqlalchemy.orm import Session

from backend.services.guest_session_service import get_guest_session
from backend.services.photo_service import get_photo

from database.repositories.guest_session_match_repository import (
    get_matches_by_guest_session,
)


def get_guest_session_matching_results(
    db: Session,
    session_id: int,
):
    # Retrieve the guest session.
    session = get_guest_session(
        db=db,
        session_id=session_id,
    )

    if session is None:
        raise ValueError("Guest session not found.")

    # Retrieve matching records for this session only.
    matching_records = get_matches_by_guest_session(
        db=db,
        guest_session_id=session_id,
    )

    results = []

    for match in matching_records:

        photo = get_photo(
            db=db,
            photo_id=match.photo_id,
        )

        # Ignore missing, incomplete, or unrelated photographs.
        if photo is None:
            continue

        if photo.event_id != session.event_id:
            continue

        if photo.processing_status != "completed":
            continue

        results.append({
            "photo_id": photo.id,
            "similarity": match.similarity,
            "original_filename": photo.original_filename,
            "file_size": photo.file_size,
            "uploaded_at": photo.uploaded_at,
        })

    return {
        "session_id": session.id,
        "status": session.status,
        "failure_reason": session.failure_reason,
        "total_matches": len(results),
        "matches": results,
    }
