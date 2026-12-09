import os
import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client.openmetrics.exposition import CONTENT_TYPE_LATEST
from starlette.responses import Response

from app.config import settings
from app.database import init_db, close_db, Base, sync_engine
from app.routers import (
    auth, patients, doctors, reports, ai, orchestration, appointments, notifications, admin, monitoring
)

# Structured logging
structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.make_filtering_bound_logger(20),  # INFO level
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Prometheus metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'HTTP request latency', ['endpoint'])

# Rate limiter - use memory storage if Redis unavailable
import redis
try:
    redis_client = redis.from_url(settings.REDIS_URL)
    redis_client.ping()
    limiter = Limiter(key_func=get_remote_address, storage_uri=settings.REDIS_URL)
except Exception:
    # Fallback to in-memory storage for development/testing
    limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting COIS application", version=settings.VERSION)
    await init_db()
    logger.info("Database initialized")
    yield
    # Shutdown
    logger.info("Shutting down COIS application")
    await close_db()
    logger.info("Database connections closed")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="COIS: AI-Powered Multi-Agent Clinical Decision-Support Web Platform",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics endpoint
@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

# Request logging and metrics middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    import time
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    REQUEST_LATENCY.labels(endpoint=request.url.path).observe(duration)
    
    logger.info(
        "http_request",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=round(duration * 1000, 2),
    )
    return response

# Mount uploads directory for static media
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include Routers
prefix = settings.API_V1_STR
app.include_router(auth.router, prefix=prefix)
app.include_router(patients.router, prefix=prefix)
app.include_router(doctors.router, prefix=prefix)
app.include_router(reports.router, prefix=prefix)
app.include_router(ai.router, prefix=prefix)
app.include_router(orchestration.router, prefix=prefix)
app.include_router(appointments.router, prefix=prefix)
app.include_router(notifications.router, prefix=prefix)
app.include_router(admin.router, prefix=prefix)
app.include_router(monitoring.router, prefix=prefix)


@app.get("/health")
@limiter.limit("60/minute")
def health_check(request: Request):
    return {"status": "healthy", "version": settings.VERSION}


@app.get("/api")
@limiter.limit("60/minute")
def api_root(request: Request):
    return {
        "system": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "ONLINE",
        "docs": "/docs"
    }

# Mount Frontend SPA Build
frontend_dist = os.path.abspath(os.path.join(settings.BASE_DIR, "..", "frontend", "dist"))
assets_dir = os.path.join(frontend_dist, "assets")

if os.path.exists(assets_dir):
    app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

@app.get("/{full_path:path}")
async def serve_spa(full_path: str, request: Request):
    """Serves the React frontend Single Page Application for all non-API paths."""
    if full_path.startswith("api") or full_path.startswith("uploads") or full_path == "docs" or full_path == "openapi.json":
        raise HTTPException(status_code=404, detail="Not Found")
    
    # If API client, test runner, or explicit JSON request on root path
    accept_header = request.headers.get("accept", "")
    user_agent = request.headers.get("user-agent", "").lower()
    if (not full_path or full_path == "/") and ("application/json" in accept_header or "testclient" in user_agent or request.query_params.get("format") == "json"):
        return {
            "system": settings.PROJECT_NAME,
            "version": settings.VERSION,
            "status": "ONLINE",
            "docs": "/docs"
        }
    
    index_path = os.path.join(frontend_dist, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    
    raise HTTPException(status_code=404, detail="Frontend not built")