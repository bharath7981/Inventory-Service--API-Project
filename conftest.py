import pytest
import pytest_asyncio
from httpx import AsyncClient
from app.main import app
from app.db import get_database, db
from app.config import get_settings
from motor.motor_asyncio import AsyncIOMotorClient

# Override settings to use a test database
def get_test_settings():
    settings = get_settings()
    settings.DATABASE_NAME = "inventory_test"
    return settings

@pytest_asyncio.fixture(scope="function")
async def test_db():
    settings = get_test_settings()
    # Connect directly to clean up
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    database = client[settings.DATABASE_NAME]
    
    # Clean up collections before test
    await database.products.drop()
    await database.stock.drop()
    await database.idempotency.drop()
    
    # Initialize indexes manually as startup event might not run in this scope exactly how we want
    # actually, better to let the app startup handle it or do it here.
    # Let's do it here to be safe and isolated.
    await database.products.create_index("sku", unique=True)
    await database.idempotency.create_index("created_at", expireAfterSeconds=60)
    
    yield database
    
    # Cleanup after test
    await database.products.drop()
    await database.stock.drop()
    await database.idempotency.drop()
    client.close()

@pytest_asyncio.fixture(scope="function")
async def client(test_db):
    # Override the dependency
    app.dependency_overrides[get_database] = lambda: test_db
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()
