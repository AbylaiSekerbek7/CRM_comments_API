from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_user
from app.crud.comments import create_comment, get_comment, list_comments_by_task, update_comment, delete_comment
from app.crud.tasks import get_task
from app.schemas.comments import CommentCreate, CommentOut, CommentUpdate
from app.db.models import User

router = APIRouter()

@router.post("", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
async def create(payload: CommentCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != "author":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only role=author can create comments")
    task = await get_task(db, payload.task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return await create_comment(db, task_id=payload.task_id, user_id=user.id, text=payload.text)

@router.get("", response_model=list[CommentOut])
async def list_by_task(task_id: UUID = Query(...), db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    return await list_comments_by_task(db, task_id)

@router.get("/{comment_id}", response_model=CommentOut)
async def get_one(comment_id: UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    comment = await get_comment(db, comment_id)
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    return comment

@router.patch("/{comment_id}", response_model=CommentOut)
async def patch(comment_id: UUID, payload: CommentUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    comment = await get_comment(db, comment_id)
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    if comment.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can edit comment")
    if payload.text is not None:
        comment.text = payload.text
    return await update_comment(db, comment)

@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove(comment_id: UUID, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    comment = await get_comment(db, comment_id)
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    if comment.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only owner can delete comment")
    await delete_comment(db, comment)
    return None
