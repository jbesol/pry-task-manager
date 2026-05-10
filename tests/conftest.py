import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.database import Base, get_db
from app.core.dependencies import get_current_user

DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Usuario falso que simula la respuesta del Auth Service
MOCK_USER = {
    "id": 1,
    "email": "test@email.com",
    "username": "testuser",
    "is_active": True
}


@pytest_asyncio.fixture(scope="function")
async def db_session():
    engine = create_async_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    AsyncTestSession = async_sessionmaker(
        bind=engine, class_=AsyncSession, expire_on_commit=False
    )
    async with AsyncTestSession() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(db_session):
    # Reemplazamos get_db con la DB de test
    app.dependency_overrides[get_db] = lambda: db_session

    # Mockeamos get_current_user para que no llame al Auth Service real
    # En tests no queremos depender de servicios externos
    app.dependency_overrides[get_current_user] = lambda: MOCK_USER

    async with AsyncClient(
        transport=ASGITransport(app=app),  # type: ignore[arg-type]
        base_url="http://test"
    ) as ac:
        yield ac

    app.dependency_overrides.clear()