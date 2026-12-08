
from pathlib import Path
from io import BytesIO
from uuid import uuid4

from fastapi import UploadFile, File
from PIL import Image

from backend.dependencies.auth import get_current_guest_session
from backend.services.guest_session_service import save_guest_selfie_path
from backend.schemas.guest_session_schema import GuestSelfieUploadResponse

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.connection import get_db

from backend.schemas.guest_session_schema import GuestSessionResponse

from backend.services.event_service import get_event_by_public_code
from backend.services.guest_session_service import create_guest_session

from backend.dependencies.auth import get_current_user
from backend.schemas.guest_session_schema import GuestSessionResponse
from backend.services.guest_session_service import get_guest_sessions_by_event ,  delete_guest_session
from backend.services.event_service import get_event


from backend.schemas.guest_session_schema import GuestSessionStatusUpdate , GuestSessionCreatedResponse
from backend.services.guest_session_service import update_guest_session_status


from backend.services.guest_session_service import  get_guest_session


router = APIRouter(
    prefix="/guest-sessions",
    tags=["Guest Sessions"]
)

MAX_SELFIE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post(
    "/{public_code}",
    response_model=GuestSessionCreatedResponse,
    status_code=status.HTTP_201_CREATED
)
def start_guest_session(
    public_code: str,
    db: Session = Depends(get_db)
):
    event = get_event_by_public_code(
        db=db,
        public_code=public_code
    )

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found."
        )

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)

    try:
        session, access_token = create_guest_session(
            db=db,
            event_id=event.id,
            expires_at=expires_at
        )

        return {
            "id": session.id,
            "event_id": session.event_id,
            "status": session.status,
            "created_at": session.created_at,
            "expires_at": session.expires_at,
            "access_token": access_token
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )




@router.get(
    "/event/{event_id}",
    response_model=list[GuestSessionResponse],
    status_code=status.HTTP_200_OK
)
def list_event_guest_sessions(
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
            detail="You do not have permission to access these sessions."
        )

    sessions = get_guest_sessions_by_event(
        db=db,
        event_id=event_id
    )

    return sessions


@router.get(
    "/{session_id}",
    response_model=GuestSessionResponse,
    status_code=status.HTTP_200_OK
)
def get_single_guest_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    session = get_guest_session(
        db=db,
        session_id=session_id
    )

    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest session not found."
        )

    event = get_event(
        db=db,
        event_id=session.event_id
    )

    if event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this session."
        )

    return session



@router.patch(
    "/{session_id}/status",
    response_model=GuestSessionResponse,
    status_code=status.HTTP_200_OK
)
def update_session_status(
    session_id: int,
    status_data: GuestSessionStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    session = get_guest_session(db=db, session_id=session_id)

    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest session not found."
        )

    event = get_event(db=db, event_id=session.event_id)

    if event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this session."
        )

    updated_session = update_guest_session_status(
        db=db,
        session_id=session_id,
        status=status_data.status
    )

    return updated_session



@router.delete(
    "/{session_id}",
    status_code=status.HTTP_200_OK
)
def remove_guest_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    session = get_guest_session(
        db=db,
        session_id=session_id
    )

    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest session not found."
        )

    event = get_event(
        db=db,
        event_id=session.event_id
    )

    if event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this session."
        )

    deleted = delete_guest_session(
        db=db,
        session_id=session_id
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Guest session could not be deleted."
        )

    return {
        "message": "Guest session deleted successfully."
    }



@router.post(
    "/{session_id}/selfie",
    response_model=GuestSelfieUploadResponse,
    status_code=status.HTTP_200_OK
)
async def upload_guest_selfie(
    session_id: int,
    file: UploadFile = File(...),
    guest_session=Depends(get_current_guest_session),
    db: Session = Depends(get_db)
):
    # Ensure the token belongs to this session
    if guest_session.id != session_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot upload a selfie for another session."
        )

    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    extension = Path(file.filename or "").suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG, PNG and WEBP images are allowed."
        )

    contents = await file.read(MAX_SELFIE_SIZE + 1)

    if not contents:
        raise HTTPException(status_code=400, detail="Empty file.")

    if len(contents) > MAX_SELFIE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Selfie must not exceed 5 MB."
        )

    try:
        image = Image.open(BytesIO(contents))
        image.verify()

        format_extensions = {
            "JPEG": {".jpg", ".jpeg"},
            "PNG": {".png"},
            "WEBP": {".webp"}
        }

        if extension not in format_extensions.get(image.format, set()):
            raise ValueError("Image extension does not match image format.")

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid or unsupported image file."
        )

    project_root = Path(__file__).resolve().parents[2]
    selfie_directory = project_root / "storage" / "selfies"
    selfie_directory.mkdir(parents=True, exist_ok=True)

    selfie_path = selfie_directory / f"{uuid4().hex}{extension}"

    try:
        selfie_path.write_bytes(contents)

        updated_session = save_guest_selfie_path(
            db=db,
            session_id=guest_session.id,
            selfie_temp_path=str(selfie_path)
        )

        if updated_session is None:
            selfie_path.unlink(missing_ok=True)
            raise HTTPException(
                status_code=404,
                detail="Guest session not found."
            )

    except Exception:
        selfie_path.unlink(missing_ok=True)
        raise

    return {
        "message": "Selfie uploaded successfully.",
        "session_id": guest_session.id,
        "status": guest_session.status
    }
