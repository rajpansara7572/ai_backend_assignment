from fastapi import FastAPI, Request
import time
import logging
from app.api.endpoints import documents, selections, testcases
from app.core.logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Backend Assignment",
    description="FastAPI Backend for parsing and browsing Markdown documents hierarchically.",
    version="1.0.0"
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware to log all incoming API requests and their processing times.
    """
    start_time = time.time()
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    logger.info(f"Completed request: {request.method} {request.url.path} with status {response.status_code} in {process_time:.4f}s")
    return response

# Include the routers
app.include_router(documents.router, tags=["Documents"])
app.include_router(selections.router, tags=["Selections"])
app.include_router(testcases.router, tags=["Test Cases"])

@app.get("/")
def root():
    return {"message": "Welcome to the AI Backend API"}
