from __future__ import annotations

from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field

class LoginRequest(BaseModel):
    user_id: UUID
    password: str = Field(min_length=1, max_length=128)

class TokenPair(BaseModel):
    token_type: str = "bearer"
    access_token: str
    access_expires_at: datetime
    refresh_token: str
    refresh_expires_at: datetime

class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=10)
