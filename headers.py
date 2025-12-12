from fastapi import Header, HTTPException
from typing import Optional
from app.core.context import client_id_ctx, request_id_ctx, transaction_id_ctx

async def validate_headers(
    x_client_source: str = Header(..., alias="X-Client-Source"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-Id"),
    x_transaction_id: Optional[str] = Header(None, alias="X-Transaction-Id")
):
    # Set context variables for logging
    client_id_ctx.set(x_client_source)
    request_id_ctx.set(x_request_id)
    transaction_id_ctx.set(x_transaction_id)
    
    return {
        "client_id": x_client_source,
        "request_id": x_request_id,
        "transaction_id": x_transaction_id
    }
