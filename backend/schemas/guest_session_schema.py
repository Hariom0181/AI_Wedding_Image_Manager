
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from pydantic import Field

class GuestSessionStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(created|processing|completed|failed|expired)$"
    )


# 1. Guest Session Creation Schema
class GuestSessionCreate(BaseModel):
    event_id: int


# 2. Guest Session Response Schema
class GuestSessionResponse(BaseModel):
    id: int
    event_id: int
    status: str
    created_at: datetime | None = None
    expires_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

class GuestSelfieUploadResponse(BaseModel):
    message: str
    session_id: int
    status: str

class GuestSessionCreatedResponse(GuestSessionResponse):
    access_token: str



class GuestPhotoMatchResponse(BaseModel):
    photo_id: int
    similarity: float
    original_filename: str
    file_size: int | None = None
    uploaded_at: datetime | None = None


class GuestMatchingResultsResponse(BaseModel):
    session_id: int
    status: str
    failure_reason: str | None = None
    total_matches: int
    matches: list[GuestPhotoMatchResponse]
