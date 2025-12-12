from fastapi import FastAPI, Depends
from app.core.middleware import LoggingMiddleware
from app.core.error_handlers import http_exception_handler, validation_exception_handler, generic_exception_handler
from fastapi.exceptions import RequestValidationError, HTTPException
from app.core.logger import setup_logging
from app.core.headers import validate_headers
from contextlib import asynccontextmanager

# Setup logging
setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.db import connect_to_mongo, get_database
    await connect_to_mongo()
    
    # Initialize Indexes
    db = await get_database()
    
    # Products: unique sku
    await db.products.create_index("sku", unique=True)
    
    # Idempotency: TTL 60s
    # Note: _id is automatically unique, so we just need the TTL on created_at
    await db.idempotency.create_index("created_at", expireAfterSeconds=60)
    
    # Stock: index on sku (optional but good for performance)
    await db.stock.create_index("sku")
    
    yield
    
    from app.db import close_mongo_connection
    await close_mongo_connection()

app = FastAPI(title="Inventory Service", lifespan=lifespan)

# Register Middleware
app.add_middleware(LoggingMiddleware)

# Register Exception Handlers
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

@app.get("/health")
async def health_check():
    from datetime import datetime
    return {"status": "ok", "timestamp": datetime.now().isoformat()}

# Include Routers
from app.api.routers import products, stock
app.include_router(products.router)
app.include_router(stock.router)
