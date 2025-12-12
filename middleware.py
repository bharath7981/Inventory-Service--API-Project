import time
import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.context import client_id_ctx, request_id_ctx, transaction_id_ctx

logger = logging.getLogger("api")

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()
        
        # Reset context vars just in case, though they are task-local
        client_id_ctx.set(None)
        request_id_ctx.set(None)
        transaction_id_ctx.set(None)

        try:
            response = await call_next(request)
            process_time = time.perf_counter() - start_time
            
            # Log details
            logger.info(
                "Request processed",
                extra={
                    "client_id": client_id_ctx.get(),
                    "request_id": request_id_ctx.get(),
                    "transaction_id": transaction_id_ctx.get(),
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "duration_ms": round(process_time * 1000, 2)
                }
            )
            return response
        except Exception as e:
            process_time = time.perf_counter() - start_time
            logger.error(f"Request failed: {str(e)}", extra={
                 "duration_ms": round(process_time * 1000, 2)
            })
            raise e
