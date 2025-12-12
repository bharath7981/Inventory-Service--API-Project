from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.models import ErrorResponse

async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            StatusCode=exc.status_code,
            StatusMessage="Error", # Could map status codes to standard reasons
            Message=exc.detail
        ).model_dump()
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(
            StatusCode=422,
            StatusMessage="Validation Error",
            Message=str(exc) # Simplify for now, could be more structured
        ).model_dump()
    )

async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            StatusCode=500,
            StatusMessage="Internal Server Error",
            Message=str(exc)
        ).model_dump()
    )
