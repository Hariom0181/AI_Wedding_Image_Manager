
from pydantic import BaseModel, EmailStr, Field


# 1. Login Request Schema
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


# 2. Login Response Schema
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
