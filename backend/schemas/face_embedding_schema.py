
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# 1. Face Embedding Creation Schema
class FaceEmbeddingCreate(BaseModel):
    photo_id: int = Field(gt=0)
    face_index: int = Field(ge=0)
    model_name: str = Field(min_length=1, max_length=100)
    embedding: list[float] = Field(min_length=1)


# 2. Face Embedding Response Schema
class FaceEmbeddingResponse(BaseModel):
    id: int
    photo_id: int
    face_index: int
    model_name: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
