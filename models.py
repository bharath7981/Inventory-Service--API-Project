from pydantic import BaseModel, Field, validator, RootModel
from typing import Literal, Optional
from datetime import datetime
from enum import Enum

# Enums
class Currency(str, Enum):
    USD = "USD"
    SAR = "SAR"

# Base Models
class ProductBase(BaseModel):
    sku: str = Field(..., min_length=1, description="Unique Stock Keeping Unit")
    name: str = Field(..., min_length=1, description="Product Name")
    price: float = Field(..., ge=0, description="Price of the product")
    currency: Currency = Field(..., description="Currency code (USD or SAR)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "sku": "PHONE-123",
                "name": "Super Phone",
                "price": 999.99,
                "currency": "USD"
            }
        }
    }

class ProductCreate(ProductBase):
    pass

class ProductOut(ProductBase):
    created_at: Optional[datetime] = None

class StockAdjustRequest(BaseModel):
    sku: str = Field(..., description="SKU to adjust")
    delta: int = Field(..., description="Allowed to be negative (decrease) or positive (increase)")
    transactionId: str = Field(..., description="Unique transaction ID for idempotency")

    model_config = {
        "json_schema_extra": {
            "example": {
                "sku": "PHONE-123",
                "delta": 5,
                "transactionId": "txn_abc123"
            }
        }
    }

class StockOut(BaseModel):
    sku: str
    quantity: int
    last_updated: Optional[datetime] = None

# Error Models (Existing)
class ErrorResponse(BaseModel):
    StatusCode: int
    StatusMessage: str
    Message: str

class ErrorEnvelope(RootModel):
    root: ErrorResponse
