from fastapi import APIRouter, Depends, HTTPException, status
from app.models import ProductCreate, ProductOut, Currency
from app.db import get_database
from app.core.headers import validate_headers
from datetime import datetime
from pymongo import ReturnDocument

router = APIRouter(prefix="/v1/products", tags=["products"])

@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(validate_headers)])
async def create_product(product: ProductCreate, db=Depends(get_database)):
    # Check for existing SKU
    existing = await db.products.find_one({"sku": product.sku})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Product with SKU '{product.sku}' already exists."
        )
    
    product_dict = product.model_dump()
    product_dict["created_at"] = datetime.utcnow()
    
    await db.products.insert_one(product_dict)
    
    # Also initialize stock to 0 for this product? Req doesn't say, but good practice. 
    # Let's keep it simple as per spec.
    
    return ProductOut(**product_dict)

@router.get("/{sku}", response_model=ProductOut, dependencies=[Depends(validate_headers)])
async def get_product(sku: str, db=Depends(get_database)):
    product = await db.products.find_one({"sku": sku})
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with SKU '{sku}' not found."
        )
    return ProductOut(**product)

@router.get("/search", response_model=list[ProductOut], dependencies=[Depends(validate_headers)]) # Bonus
async def search_products(q: str, limit: int = 10, db=Depends(get_database)):
    cursor = db.products.find({"name": {"$regex": q, "$options": "i"}}).limit(limit)
    products = await cursor.to_list(length=limit)
    return [ProductOut(**p) for p in products]
