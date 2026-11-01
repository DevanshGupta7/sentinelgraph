from fastapi import FastAPI, status, Request, Response
import logging
import time
import uuid
from pydantic import BaseModel, Field

logging.basicConfig(
    filename="sentinelgraph-phase1.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="SentinelGraph",
    description="An intelligent API security gateway",
    version="0.1.0")

class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    
@app.middleware("http")
async def request_logger(request: Request, call_next):
    start_time = time.perf_counter()
    
    try:
        request_id = str(uuid.uuid4())
        
        response: Response = await call_next(request)
        
        process_time = time.perf_counter() - start_time
        
        response.headers["X-Process-Time"] = str(round(process_time, 6))
        
        logger.info(
            "Request ID: %s | %s %s | Status: %s | Duration: %.6f seconds",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            process_time
        )
        
        return response
    
    except Exception:
        process_time = time.perf_counter() - start_time
        
        logger.exception(
            "%s %s | Status: 500 | Duration: %.6f seconds",
            request.method,
            request.url.path,
            process_time
        )

        raise

@app.get("/health", status_code=status.HTTP_200_OK)
def health():
    return {
        "status": "healthy",
        "service": "SentinelGraph"
    }

@app.post("/api/search", status_code=status.HTTP_200_OK)
def search(request: SearchRequest):
    logger.info("Search request received")
    
    return {
        "query": request.query,
        "status": "success"
    }

@app.post("/api/expensive", status_code=status.HTTP_200_OK)
def exp(request: SearchRequest):
    logger.info("Expensive operation started")

    time.sleep(3)

    logger.info("Expensive operation completed")

    return {
        "query": request.query,
        "status": "completed"
    }
