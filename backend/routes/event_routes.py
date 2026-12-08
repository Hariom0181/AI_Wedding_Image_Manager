
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.connection import get_db
from backend.dependencies.auth import get_current_user
from backend.schemas.event_schema import EventCreate, EventResponse
from backend.services.event_service import create_event
from backend.services.event_service import (
    create_event,
    get_events_by_owner,
    get_event
)

from backend.schemas.event_schema import (
    EventCreate,
    EventResponse,
    EventUpdate
)

from backend.services.event_service import update_event

from backend.services.event_service import delete_event

router = APIRouter(
    prefix="/events",
    tags=["Events"]
)


@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        new_event = create_event(
            db=db,
            owner_id=current_user.id,
            event_name=event_data.event_name,
            event_date=event_data.event_date
        )
        return new_event

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.get(
    "/",
    response_model=list[EventResponse],
    status_code=status.HTTP_200_OK
)
def get_my_events(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    events = get_events_by_owner(
        db=db,
        owner_id=current_user.id
    )

    return events

@router.get(
    "/{event_id}",
    response_model=EventResponse,
    status_code=status.HTTP_200_OK
)
def get_event_details(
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
            detail="You do not have permission to access this event."
        )

    return event


@router.patch(
    "/{event_id}",
    response_model=EventResponse,
    status_code=status.HTTP_200_OK
)
def update_event_details(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    event = get_event(db=db, event_id=event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found."
        )

    if event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this event."
        )

    try:
        updated_event = update_event(
            db=db,
            event_id=event_id,
            **event_data.model_dump(exclude_unset=True)
        )
        return updated_event

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_200_OK
)
def delete_event_details(
    event_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    event = get_event(db=db, event_id=event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found."
        )

    if event.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this event."
        )

    try:
        delete_event(db=db, event_id=event_id)

        return {
            "message": "Event deleted successfully.",
            "event_id": event_id
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )
