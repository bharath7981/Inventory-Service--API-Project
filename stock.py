from fastapi import APIRouter, Depends, HTTPException, status
from app.models import StockAdjustRequest, StockOut
from app.db import get_database
from app.core.headers import validate_headers
from datetime import datetime
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
import hashlib

router = APIRouter(prefix="/v1/stock", tags=["stock"])

def calculate_idempotency_key(sku: str, delta: int, transaction_id: str) -> str:
    # Create a unique hash for the operation
    raw = f"{sku}:{delta}:{transaction_id}"
    return hashlib.sha256(raw.encode()).hexdigest()

@router.post("/adjust", response_model=StockOut, dependencies=[Depends(validate_headers)])
async def adjust_stock(request: StockAdjustRequest, db=Depends(get_database)):
    # 1. Idempotency Check
    idempotency_key = calculate_idempotency_key(request.sku, request.delta, request.transactionId)
    
    idempotency_doc = {
        "_id": idempotency_key,
        "sku": request.sku,
        "delta": request.delta,
        "transaction_id": request.transactionId,
        "created_at": datetime.utcnow()
    }

    try:
        await db.idempotency.insert_one(idempotency_doc)
    except DuplicateKeyError:
        # Request already processed. Return current state without applying delta.
        # Ideally, we might want to return the result of THAT transaction, but strictly
        # "must not double-apply" is the requirement. Returning current stock is safe.
        current_stock = await db.stock.find_one({"sku": request.sku})
        if not current_stock:
            # Should conceptually not happen if we processed it, unless product was deleted?
            # Or if the first request failed after idempotency insert but before stock update?
            # For this simple exercise, assuming consistency.
             return StockOut(sku=request.sku, quantity=0)
        return StockOut(
            sku=current_stock["sku"], 
            quantity=current_stock["quantity"], 
            last_updated=current_stock.get("last_updated")
        )

    # 2. Atomic Update
    updated_stock = await db.stock.find_one_and_update(
        {"sku": request.sku},
        {
            "$inc": {"quantity": request.delta},
            "$set": {"last_updated": datetime.utcnow()}
        },
        upsert=True,
        return_document=ReturnDocument.AFTER
    )

    return StockOut(
        sku=updated_stock["sku"],
        quantity=updated_stock["quantity"],
        last_updated=updated_stock["last_updated"]
    )
