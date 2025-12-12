import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_product(client: AsyncClient):
    response = await client.post(
        "/v1/products",
        json={"sku": "TEST-1", "name": "Test Product", "price": 10.0, "currency": "USD"},
        headers={"X-Client-Source": "pytest"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["sku"] == "TEST-1"
    assert "created_at" in data

@pytest.mark.asyncio
async def test_create_duplicate_product(client: AsyncClient):
    # First create
    await client.post(
        "/v1/products",
        json={"sku": "TEST-DUP", "name": "First", "price": 10.0, "currency": "USD"},
        headers={"X-Client-Source": "pytest"}
    )
    
    # Second create with same SKU
    response = await client.post(
        "/v1/products",
        json={"sku": "TEST-DUP", "name": "Second", "price": 20.0, "currency": "USD"},
        headers={"X-Client-Source": "pytest"}
    )
    assert response.status_code == 409
    data = response.json()
    assert data["StatusCode"] == 409

@pytest.mark.asyncio
async def test_create_invalid_product(client: AsyncClient):
    # Negative Price
    response = await client.post(
        "/v1/products",
        json={"sku": "TEST-BAD", "name": "Bad", "price": -5.0, "currency": "USD"},
        headers={"X-Client-Source": "pytest"}
    )
    assert response.status_code == 422

    # Invalid Currency
    response = await client.post(
        "/v1/products",
        json={"sku": "TEST-BAD-2", "name": "Bad", "price": 5.0, "currency": "EUR"},
        headers={"X-Client-Source": "pytest"}
    )
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_get_product(client: AsyncClient):
    # Create first
    await client.post(
        "/v1/products",
        json={"sku": "GET-ME", "name": "Find Me", "price": 100.0, "currency": "SAR"},
        headers={"X-Client-Source": "pytest"}
    )
    
    # Get exists
    response = await client.get("/v1/products/GET-ME", headers={"X-Client-Source": "pytest"})
    assert response.status_code == 200
    assert response.json()["sku"] == "GET-ME"
    
    # Get missing
    response = await client.get("/v1/products/MISSING", headers={"X-Client-Source": "pytest"})
    assert response.status_code == 404
