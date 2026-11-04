import time
import uuid

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from app.core.logging import get_logger

logger = get_logger("middleware")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:

        start_time = time.perf_counter()
        request_id = str(uuid.uuid4())

        request.state.request_id = request_id

        try:
            response = await call_next(request)

        except Exception:
            process_time = time.perf_counter() - start_time

            logger.exception(
                "Unhandled request exception | "
                "request_id=%s | method=%s | path=%s | "
                "status=500 | duration=%.6f seconds",
                request_id,
                request.method,
                request.url.path,
                process_time,
            )

            response = JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"},
            )

        process_time = time.perf_counter() - start_time

        response.headers["X-Process-Time"] = str(round(process_time, 6))
        response.headers["X-Request-ID"] = request_id

        logger.info(
            "Request completed | "
            "request_id=%s | method=%s | path=%s | "
            "status=%s | duration=%.6f seconds",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            process_time,
        )

        return response
