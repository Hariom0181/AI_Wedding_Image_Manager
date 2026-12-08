
from sqlalchemy.orm import Session

from database.models import GuestSessionMatch


def create_guest_session_match(
    db: Session,
    guest_session_id: int,
    photo_id: int,
    similarity: float,
    commit: bool = True
):
    match = GuestSessionMatch(
        guest_session_id=guest_session_id,
        photo_id=photo_id,
        similarity=similarity
    )

    db.add(match)

    if commit:
        db.commit()
        db.refresh(match)
    else:
        db.flush()

    return match


def get_matches_by_guest_session(
    db: Session,
    guest_session_id: int
):
    return (
        db.query(GuestSessionMatch)
        .filter(
            GuestSessionMatch.guest_session_id == guest_session_id
        )
        .order_by(GuestSessionMatch.similarity.desc())
        .all()
    )


def delete_matches_by_guest_session(
    db: Session,
    guest_session_id: int,
    commit: bool = True
):
    matches = get_matches_by_guest_session(
        db,
        guest_session_id
    )

    count = len(matches)

    for match in matches:
        db.delete(match)

    if commit:
        db.commit()
    else:
        db.flush()

    return count
