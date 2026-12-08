
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# 1. Event Creation Schema
class EventCreate(BaseModel):
    event_name: str = Field(min_length=2, max_length=150)
    event_date: datetime | None = None


# 2. Event Update Schema
class EventUpdate(BaseModel):
    event_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )
    event_date: datetime | None = None


# 3. Event Response Schema
class EventResponse(BaseModel):
    id: int
    owner_id: int
    event_name: str
    event_date: datetime | None = None
    public_code: str
    gallery_status: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
