import httpx
import pytest_asyncio
from app.main import app
from app.database import get_pool, close_pool


@pytest_asyncio.fixture(scope="session")
async def db_pool():
    await get_pool()
    yield
    await close_pool()


@pytest_asyncio.fixture
async def client(db_pool):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
