from __future__ import annotations

from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import Task

async def create_task(db: AsyncSession, *, user_id: UUID, description: str) -> Task:
    task = Task(user_id=user_id, description=description)
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task

async def get_task(db: AsyncSession, task_id: UUID) -> Task | None:
    res = await db.execute(select(Task).where(Task.id == task_id))
    return res.scalar_one_or_none()

async def list_tasks(db: AsyncSession) -> list[Task]:
    res = await db.execute(select(Task).order_by(Task.created_at.desc()))
    return list(res.scalars().all())

async def update_task(db: AsyncSession, task: Task) -> Task:
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task

async def delete_task(db: AsyncSession, task: Task) -> None:
    await db.delete(task)
    await db.commit()
