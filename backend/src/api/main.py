from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time
import logging

from src.api.dependencies import initialize_dependencies
from src.api.routes import (
    bidding, campaigns, models, features,
    analytics, monitoring, simulation
)
from src.utils.logger import get_logger
from src.utils.helpers import load_config

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting AuroraBid API server...")
    try:
        initialize_dependencies()
        logger.info("All dependencies initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize dependencies: {e}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down AuroraBid API server...")


# Create FastAPI app with lifespan management
app = FastAPI(
    title="AuroraBid API",
    description="Real-time bidding platform with reinforcement learning capabilities",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)


# Custom middleware for request logging and timing
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    # Log incoming request
    logger.info(f"Incoming request: {request.method} {request.url}")

    try:
        response = await call_next(request)
        process_time = time.time() - start_time

        # Log response
        logger.info(
            f"Request completed: {request.method} {request.url} - "
            f"Status: {response.status_code} - Duration: {process_time:.3f}s"
        )

        # Add timing header
        response.headers["X-Process-Time"] = str(process_time)

        return response

    except Exception as e:
        process_time = time.time() - start_time
        logger.error(
            f"Request failed: {request.method} {request.url} - "
            f"Error: {str(e)} - Duration: {process_time:.3f}s"
        )
        raise


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception handler caught: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc),
            "path": str(request.url),
            "timestamp": time.time()
        }
    )


# Include API routes
app.include_router(bidding.router)
app.include_router(campaigns.router)
app.include_router(models.router)
app.include_router(features.router)
app.include_router(analytics.router)
app.include_router(monitoring.router)
app.include_router(simulation.router)


# Root endpoints
@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "Welcome to AuroraBid API",
        "version": "1.0.0",
        "description": "Real-time bidding platform with reinforcement learning capabilities",
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "timestamp": time.time()
    }


@app.get("/api/v1")
async def api_info():
    """API information endpoint"""
    return {
        "api_version": "v1",
        "endpoints": {
            "bidding": "/api/v1/bid",
            "campaigns": "/api/v1/campaigns",
            "models": "/api/v1/models",
            "features": "/api/v1/features",
            "analytics": "/api/v1/analytics",
            "monitoring": "/api/v1/monitoring",
            "simulation": "/api/v1/simulation"
        },
        "timestamp": time.time()
    }


# Legacy compatibility endpoint (from original MVP)
@app.post("/bid")
async def legacy_bid_endpoint(request: Request):
    """Legacy bid endpoint for backward compatibility"""
    try:
        # Forward to new bidding endpoint
        from src.api.routes.bidding import bid
        from src.api.models import BidRequest

        body = await request.json()
        bid_request = BidRequest(**body)

        # Get dependencies manually for legacy endpoint
        from src.api.dependencies import get_feature_store, get_strategy_wrapper

        feature_store = get_feature_store()
        strategy = get_strategy_wrapper()

        # Create a dummy latency tracker
        class DummyTracker:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def get_latency_ms(self): return 0.0

        result = await bid(bid_request, feature_store, strategy, DummyTracker())
        return result

    except Exception as e:
        logger.error(f"Legacy bid endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    # Load server configuration
    try:
        config = load_config("config/serving.yaml")
        host = config["server"]["host"]
        port = config["server"]["port"]
        reload = config["server"]["reload"]
    except Exception as e:
        logger.warning(f"Failed to load server config: {e}, using defaults")
        host = "0.0.0.0"
        port = 8000
        reload = True

    logger.info(f"Starting server on {host}:{port}")
    uvicorn.run(
        "src.api.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )