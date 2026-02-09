from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_user, allow_self_or_author
from app.core.security import hash_password
from app.crud.users import create_user, get_user, list_users, update_user, delete_user
from app.schemas.users import UserCreate, UserOut, UserUpdate
from app.db.models import User

router = APIRouter()

@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    user = await create_user(db, password=payload.password, role=payload.role)
    return user

@router.get("/{user_id}", response_model=UserOut)
async def get_by_id(user_id: UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    allow_self_or_author(user_id, current_user)
    user = await get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@router.get("", response_model=list[UserOut])
async def get_all(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "author":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return await list_users(db)

@router.patch("/{user_id}", response_model=UserOut)
async def patch_user(user_id: UUID, payload: UserUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    allow_self_or_author(user_id, current_user)
    user = await get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if payload.password is not None:
        user.password_hash = hash_password(payload.password)

    if payload.role is not None:
        if current_user.role != "author":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only author can change role")
        user.role = payload.role

    return await update_user(db, user)

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_user(user_id: UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    allow_self_or_author(user_id, current_user)
    user = await get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    await delete_user(db, user)
    return None
