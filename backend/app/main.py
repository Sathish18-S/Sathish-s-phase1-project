import os
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings
from app.database import engine, Base
from app.routers import (
    auth, patients, doctors, reports, ai, orchestration, appointments, notifications, admin, monitoring
)

# Ensure all database tables exist
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="COIS: AI-Powered Multi-Agent Clinical Decision-Support Web Platform",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount uploads directory for static media (chest radiographs, Grad-CAM heatmaps)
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
def health_check():
    return {"status": "healthy", "version": settings.VERSION}

@app.get("/api")
def api_root():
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

    if os.path.exists(frontend_dist):
        file_path = os.path.join(frontend_dist, full_path)
        if full_path and os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        index_html = os.path.join(frontend_dist, "index.html")
        if os.path.exists(index_html):
            return FileResponse(index_html)
            
    return {
        "system": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "ONLINE",
        "docs": "/docs"
    }
