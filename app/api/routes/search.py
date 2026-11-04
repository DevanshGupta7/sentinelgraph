from fastapi import APIRouter, Request, status

from app.core.logging import get_logger
from app.models.requests import SearchRequest

router = APIRouter()

logger = get_logger("search")


@router.post(
    "/api/search",
    status_code=status.HTTP_200_OK,
)
def search(
    request: SearchRequest,
    http_request: Request,
):
    logger.info(
        "Search request received | request_id=%s",
        http_request.state.request_id,
    )

    return {
        "query": request.query,
        "status": "success",
    }
