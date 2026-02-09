from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

class CommentCreate(BaseModel):
    task_id: UUID
    text: str = Field(min_length=1, max_length=1000)

class CommentOut(BaseModel):
    id: UUID
    task_id: UUID
    user_id: UUID
    text: str
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class CommentUpdate(BaseModel):
    text: Optional[str] = Field(default=None, min_length=1, max_length=1000)
