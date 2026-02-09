from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

class TaskCreate(BaseModel):
    description: str = Field(min_length=1, max_length=1000)

class TaskOut(BaseModel):
    id: UUID
    user_id: UUID
    description: str
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class TaskUpdate(BaseModel):
    description: Optional[str] = Field(default=None, min_length=1, max_length=1000)
