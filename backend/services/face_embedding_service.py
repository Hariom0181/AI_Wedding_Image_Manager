
import json

from sqlalchemy.orm import Session

from database.repositories.face_embedding_repository import (
    create_face_embedding as repo_create_face_embedding,
    get_embedding_by_id as repo_get_embedding_by_id,
    get_embeddings_by_photo as repo_get_embeddings_by_photo,
    get_embeddings_by_event as repo_get_embeddings_by_event,
    delete_embeddings_by_photo as repo_delete_embeddings_by_photo,
    delete_embedding as repo_delete_embedding
)

from database.repositories.photo_repository import get_photo_by_id


def create_face_embedding(
    db: Session,
    photo_id: int,
    face_index: int,
    model_name: str,
    embedding,
    commit: bool = True
):
    # Verify that the photo exists
    photo = get_photo_by_id(db, photo_id)

    if not photo:
        raise ValueError("Photo does not exist.")

    if face_index < 0:
        raise ValueError("Face index cannot be negative.")

    if not model_name or not model_name.strip():
        raise ValueError("Model name cannot be empty.")

    # Convert embedding vector into JSON
    if hasattr(embedding, "tolist"):
        embedding = embedding.tolist()

    if not isinstance(embedding, (list, tuple)):
        raise ValueError("Embedding must be a list or array.")

    if not embedding:
        raise ValueError("Embedding cannot be empty.")

    if not all(
        isinstance(value, (int, float)) and
        not isinstance(value, bool)
        for value in embedding
    ):
        raise ValueError("Embedding must contain numeric values.")

    embedding_json = json.dumps(embedding)

    return repo_create_face_embedding(
        db=db,
        photo_id=photo_id,
        face_index=face_index,
        model_name=model_name.strip(),
        embedding_json=embedding_json,
        commit=commit
    )


def get_embedding(db: Session, embedding_id: int):
    return repo_get_embedding_by_id(db, embedding_id)


def get_embeddings_by_photo(db: Session, photo_id: int):
    return repo_get_embeddings_by_photo(db, photo_id)


def get_embeddings_by_event(db: Session, event_id: int):
    return repo_get_embeddings_by_event(db, event_id)


def get_embedding_vector(db: Session, embedding_id: int):
    embedding = repo_get_embedding_by_id(db, embedding_id)

    if not embedding:
        return None

    return json.loads(embedding.embedding_json)


def delete_embeddings_by_photo(
    db: Session,
    photo_id: int,
    commit: bool = True
):
    return repo_delete_embeddings_by_photo(
        db=db,
        photo_id=photo_id,
        commit=commit
    )


def delete_embedding(db: Session, embedding_id: int):
    return repo_delete_embedding(db, embedding_id)
