
from sqlalchemy.orm import Session
from database.models import FaceEmbedding, Photo


def create_face_embedding(
    db: Session,
    photo_id: int,
    face_index: int,
    model_name: str,
    embedding_json: str,
    commit: bool = True
):
    embedding = FaceEmbedding(
        photo_id=photo_id,
        face_index=face_index,
        model_name=model_name,
        embedding_json=embedding_json
    )

    db.add(embedding)

    if commit:
        db.commit()
        db.refresh(embedding)
    else:
        db.flush()

    return embedding


def get_embedding_by_id(db: Session, embedding_id: int):
    return db.query(FaceEmbedding).filter(
        FaceEmbedding.id == embedding_id
    ).first()


def get_embeddings_by_photo(db: Session, photo_id: int):
    return db.query(FaceEmbedding).filter(
        FaceEmbedding.photo_id == photo_id
    ).all()


def get_embeddings_by_event(db: Session, event_id: int):
    return (
        db.query(FaceEmbedding)
        .join(Photo, FaceEmbedding.photo_id == Photo.id)
        .filter(Photo.event_id == event_id)
        .all()
    )


def delete_embeddings_by_photo(
    db: Session,
    photo_id: int,
    commit: bool = True
):
    embeddings = get_embeddings_by_photo(db, photo_id)

    if not embeddings:
        return 0

    count = len(embeddings)

    for embedding in embeddings:
        db.delete(embedding)

    if commit:
        db.commit()
    else:
        db.flush()

    return count


def delete_embedding(db: Session, embedding_id: int):
    embedding = get_embedding_by_id(db, embedding_id)

    if not embedding:
        return False

    db.delete(embedding)
    db.commit()

    return True
