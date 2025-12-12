import pytest
from httpx import AsyncClient
import asyncio

@pytest.mark.asyncio
async def test_stock_adjustment_idempotency(client: AsyncClient):
    # Initial adjust
    payload = {
        "sku": "STOCK-TEST",
        "delta": 10,
        "transactionId": "txn_123"
    }
    
    response = await client.post(
        "/v1/stock/adjust",
        json=payload,
        headers={"X-Client-Source": "pytest"}
    )
    assert response.status_code == 200
    assert response.json()["quantity"] == 10
    
    # Replay - Same transaction ID
    response = await client.post(
        "/v1/stock/adjust",
        json=payload,
        headers={"X-Client-Source": "pytest"}
    )
    assert response.status_code == 200
    # Should stay 10, not 20
    assert response.json()["quantity"] == 10
    
    # New transaction - different ID
    payload["transactionId"] = "txn_124"
    payload["delta"] = 5
    response = await client.post(
        "/v1/stock/adjust",
        json=payload,
        headers={"X-Client-Source": "pytest"}
    )
    assert response.status_code == 200
    # Should be 10 + 5 = 15
    assert response.json()["quantity"] == 15

@pytest.mark.asyncio
async def test_missing_header_fails(client: AsyncClient):
    response = await client.post(
        "/v1/stock/adjust",
        json={"sku": "fail", "delta": 1, "transactionId": "1"},
        # No X-Client-Source
    )
    assert response.status_code == 422
