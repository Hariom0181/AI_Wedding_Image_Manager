
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# 1. Photo Response Schema
class PhotoResponse(BaseModel):
    id: int
    event_id: int
    original_filename: str
    file_size: int | None = None
    processing_status: str
    uploaded_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


# 2. Photo Status Update Schema
class PhotoStatusUpdate(BaseModel):
    processing_status: str = Field(
        pattern="^(pending|processing|completed|failed)$"
    )
