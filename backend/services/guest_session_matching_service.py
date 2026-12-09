
import logging
from pathlib import Path
import logging
from threading import Lock

from database.connection import SessionLocal
from sqlalchemy.orm import Session

from backend.services.guest_session_service import (
    get_guest_session,
    update_guest_session_status,
    save_guest_selfie_path,
    save_guest_session_failure_reason,
)
from backend.services.guest_matching_service import GuestMatchingService

from database.repositories.guest_session_match_repository import (
    create_guest_session_match,
    delete_matches_by_guest_session,
)

logger = logging.getLogger(__name__)


def _delete_selfie_safely(selfie_path: str) -> None:
    """Delete a selfie only when it belongs to storage/selfies."""

    project_root = Path(__file__).resolve().parents[2]
    selfie_directory = (project_root / "storage" / "selfies").resolve()

    try:
        resolved_path = Path(selfie_path).resolve()

        if resolved_path.is_relative_to(selfie_directory):
            resolved_path.unlink(missing_ok=True)

    except OSError:
        logger.exception("Could not delete guest selfie: %s", selfie_path)


def process_guest_session_matches(
    db: Session,
    session_id: int,
    matching_service: GuestMatchingService,
):
    """
    Process a guest selfie, persist matching photos,
    and update the guest session status.
    """

    session = get_guest_session(db, session_id)

    if session is None:
        raise ValueError("Guest session not found.")

    if session.status == "expired":
        raise ValueError("Guest session has expired.")

    if not session.selfie_temp_path:
        raise ValueError("Guest selfie is not available.")

    selfie_path = session.selfie_temp_path

    try:
        # Mark processing before running the AI pipeline.
        update_guest_session_status(
            db=db,
            session_id=session_id,
            status="processing",
        )
        save_guest_session_failure_reason(
            db=db,
            session_id=session_id,
            failure_reason=None,
        )

        # Find matching photos for this event.
        result = matching_service.find_matching_photos(
            db=db,
            event_id=session.event_id,
            selfie_path=selfie_path,
        )

        # Replace any previous results.
        delete_matches_by_guest_session(
            db=db,
            guest_session_id=session_id,
            commit=False,
        )

        # Store all matching photos.
        for match in result["matches"]:
            create_guest_session_match(
                db=db,
                guest_session_id=session_id,
                photo_id=match["photo_id"],
                similarity=match["similarity"],
                commit=False,
            )

        # Commit all matching results together.
        db.commit()

        # Mark the session as completed.
        update_guest_session_status(
            db=db,
            session_id=session_id,
            status="completed",
        )

        # Clear the stored selfie path and remove the temporary file.
        save_guest_selfie_path(
            db=db,
            session_id=session_id,
            selfie_temp_path=None,
        )

        _delete_selfie_safely(selfie_path)

        return result

    except Exception as error:
        db.rollback()

        try:
            save_guest_session_failure_reason(
                db=db,
                session_id=session_id,
                failure_reason=str(error)[:500],
            )

            update_guest_session_status(
                db=db,
                session_id=session_id,
                status="failed",
            )

        except Exception:
            db.rollback()
            logger.exception(
                "Could not update failure details for guest session %s.",
                session_id,
            )

        raise


logger = logging.getLogger(__name__)

_background_matching_service = None
_background_matching_lock = Lock()


def process_guest_session_matches_in_background(session_id: int):
    """
    Process guest matching in the background.

    Uses an independent database session and reuses
    the AI matching service across guest requests.
    """

    global _background_matching_service

    db = SessionLocal()

    try:
        with _background_matching_lock:

            # Initialize the AI service only once.
            if _background_matching_service is None:
                _background_matching_service = GuestMatchingService()

            result = process_guest_session_matches(
                db=db,
                session_id=session_id,
                matching_service=_background_matching_service,
            )

        logger.info(
            "Guest matching completed for session %s: %s",
            session_id,
            result,
        )

    except Exception:
        logger.exception(
            "Background guest matching failed for session %s",
            session_id,
        )

        # Fallback: ensure the session is marked failed.
        try:
            session = get_guest_session(
                db=db,
                session_id=session_id,
            )

            if session is not None and session.status != "failed":
                update_guest_session_status(
                    db=db,
                    session_id=session_id,
                    status="failed",
                )

        except Exception:
            db.rollback()
            logger.exception(
                "Could not update failed guest session %s",
                session_id,
            )

    finally:
        db.close()
