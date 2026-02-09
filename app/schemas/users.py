from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field

Role = Literal["author", "user"]

class UserCreate(BaseModel):
    password: str = Field(min_length=6, max_length=128)
    role: Role

class UserOut(BaseModel):
    id: UUID
    role: Role
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class UserUpdate(BaseModel):
    password: Optional[str] = Field(default=None, min_length=6, max_length=128)
    role: Optional[Role] = None
