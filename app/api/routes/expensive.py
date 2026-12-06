import time

from fastapi import APIRouter, Request, status

from app.core.logging import get_logger
from app.models.requests import ExpensiveRequest

router = APIRouter()

logger = get_logger("expensive")


@router.post(
    "/api/expensive",
    status_code=status.HTTP_200_OK,
)
def expensive_operation(
    request: ExpensiveRequest,
    http_request: Request,
):
    request_id = http_request.state.request_id

    logger.info(
        "Expensive operation started | request_id=%s",
        request_id,
    )

    time.sleep(3)

    logger.info(
        "Expensive operation completed | request_id=%s",
        request_id,
    )

    return {
        "query": request.query,
        "status": "completed",
    }
