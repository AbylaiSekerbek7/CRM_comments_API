from __future__ import annotations

import uuid
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import User, RefreshToken
from app.core.security import verify_password, create_access_token, create_refresh_token

def _now_utc() -> datetime:
    return datetime.now(timezone.utc)

async def authenticate_user(db: AsyncSession, *, user_id: UUID, password: str) -> User | None:
    res = await db.execute(select(User).where(User.id == user_id))
    user = res.scalar_one_or_none()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user

async def issue_tokens(db: AsyncSession, *, user: User):
    access_token, access_exp = create_access_token(user_id=user.id, role=user.role)
    jti = uuid.uuid4().hex
    refresh_token, refresh_exp = create_refresh_token(user_id=user.id, jti=jti)

    db.add(RefreshToken(user_id=user.id, jti=jti, expires_at=refresh_exp, revoked=False))
    await db.commit()

    return {
        "token_type": "bearer",
        "access_token": access_token,
        "access_expires_at": access_exp,
        "refresh_token": refresh_token,
        "refresh_expires_at": refresh_exp,
    }

async def rotate_refresh_token(db: AsyncSession, *, user_id: UUID, jti: str):
    res = await db.execute(select(RefreshToken).where(RefreshToken.jti == jti, RefreshToken.user_id == user_id))
    token_row = res.scalar_one_or_none()
    if not token_row or token_row.revoked:
        return None
    if token_row.expires_at <= _now_utc():
        return None

    token_row.revoked = True
    db.add(token_row)
    await db.commit()

    res2 = await db.execute(select(User).where(User.id == user_id))
    user = res2.scalar_one_or_none()
    if not user:
        return None

    return await issue_tokens(db, user=user)
