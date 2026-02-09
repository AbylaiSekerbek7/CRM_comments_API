import os
import asyncio
import pytest
from httpx import AsyncClient

os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/crm_comments")

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def client():
    from app.main import app
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
