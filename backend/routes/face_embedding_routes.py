
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.connection import get_db
from backend.dependencies.auth import get_current_user

from backend.services.face_embedding_service import delete_embedding


from backend.schemas.face_embedding_schema import FaceEmbeddingCreate
from backend.services.face_embedding_service import create_face_embedding

from backend.schemas.face_embedding_schema import FaceEmbeddingResponse

from backend.services.face_embedding_service import get_embedding

from backend.services.face_embedding_service import get_embeddings_by_photo
from backend.services.photo_service import get_photo
from backend.services.event_service import get_event

from backend.services.face_embedding_service import get_embeddings_by_event
from backend.services.event_service import get_event

router = APIRouter(
    prefix="/face-embeddings",
    tags=["Face Embeddings"]
)


@router.get(
    "/photo/{photo_id}",
    response_model=list[FaceEmbeddingResponse],
    status_code=status.HTTP_200_OK
)
def get_photo_face_embeddings(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    photo = get_photo(
        db=db,
        photo_id=photo_id
    )

    if photo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found."
        )

    event = get_event(
        db=db,
        event_id=photo.event_id
    )

    if event is None or event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access these embeddings."
        )

    embeddings = get_embeddings_by_photo(
        db=db,
        photo_id=photo_id
    )

    return embeddings



@router.get(
    "/event/{event_id}",
    response_model=list[FaceEmbeddingResponse],
    status_code=status.HTTP_200_OK
)
def get_event_face_embeddings(
    event_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    event = get_event(
        db=db,
        event_id=event_id
    )

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found."
        )

    if event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access these embeddings."
        )

    embeddings = get_embeddings_by_event(
        db=db,
        event_id=event_id
    )

    return embeddings



@router.get(
    "/{embedding_id}",
    response_model=FaceEmbeddingResponse,
    status_code=status.HTTP_200_OK
)
def get_face_embedding_details(
    embedding_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    embedding = get_embedding(
        db=db,
        embedding_id=embedding_id
    )

    if embedding is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Face embedding not found."
        )

    photo = get_photo(
        db=db,
        photo_id=embedding.photo_id
    )

    if photo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated photo not found."
        )

    event = get_event(
        db=db,
        event_id=photo.event_id
    )

    if event is None or event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this embedding."
        )

    return embedding



@router.post(
    "/",
    response_model=FaceEmbeddingResponse,
    status_code=status.HTTP_201_CREATED
)
def add_face_embedding(
    embedding_data: FaceEmbeddingCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    photo = get_photo(
        db=db,
        photo_id=embedding_data.photo_id
    )

    if photo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found."
        )

    event = get_event(
        db=db,
        event_id=photo.event_id
    )

    if event is None or event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to add embeddings to this photo."
        )

    try:
        new_embedding = create_face_embedding(
            db=db,
            photo_id=embedding_data.photo_id,
            face_index=embedding_data.face_index,
            model_name=embedding_data.model_name,
            embedding=embedding_data.embedding
        )

        return new_embedding

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )



@router.delete(
    "/{embedding_id}",
    status_code=status.HTTP_200_OK
)
def remove_face_embedding(
    embedding_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    embedding = get_embedding(
        db=db,
        embedding_id=embedding_id
    )

    if embedding is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Face embedding not found."
        )

    photo = get_photo(
        db=db,
        photo_id=embedding.photo_id
    )

    if photo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated photo not found."
        )

    event = get_event(
        db=db,
        event_id=photo.event_id
    )

    if event is None or event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this embedding."
        )

    delete_embedding(
        db=db,
        embedding_id=embedding_id
    )

    return {
        "message": "Face embedding deleted successfully.",
        "embedding_id": embedding_id
    }
