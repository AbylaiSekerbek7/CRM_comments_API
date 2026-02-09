from __future__ import annotations

from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import Comment

async def create_comment(db: AsyncSession, *, task_id: UUID, user_id: UUID, text: str) -> Comment:
    comment = Comment(task_id=task_id, user_id=user_id, text=text)
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return comment

async def get_comment(db: AsyncSession, comment_id: UUID) -> Comment | None:
    res = await db.execute(select(Comment).where(Comment.id == comment_id))
    return res.scalar_one_or_none()

async def list_comments_by_task(db: AsyncSession, task_id: UUID) -> list[Comment]:
    res = await db.execute(select(Comment).where(Comment.task_id == task_id).order_by(Comment.created_at.desc()))
    return list(res.scalars().all())

async def update_comment(db: AsyncSession, comment: Comment) -> Comment:
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return comment

async def delete_comment(db: AsyncSession, comment: Comment) -> None:
    await db.delete(comment)
    await db.commit()
