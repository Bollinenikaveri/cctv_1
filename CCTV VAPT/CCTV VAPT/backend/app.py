"""FastAPI application entry point."""

import os
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import asyncio

# Enforce ProactorEventLoop on Windows to support subprocesses (needed for Nmap)
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Load environment variables from .env file
load_dotenv()

from core.config import get_settings
from core.db import initialize_database
from api import (
    ai,
    analytics,
    auth,
    auth_google,
    cve,
    db_status,
    details,
    devices,
    discovery,
    exports,
    ml,
    reports,
    scans,
    scan_orchestration,
    schedules,
    scan_status,
    websocket,
    real_network_scan,
    shodan,
)
from api import settings as settings_api


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await initialize_database()
    
    # Initialize scheduler for scheduled scans
    from modules.scheduler import initialize_scheduler, shutdown_scheduler
    await initialize_scheduler()
    print("✅ Scheduler initialized")
    
    # Load ML models
    try:
        from ml.ml_orchestrator import get_ml_orchestrator
        ml_orchestrator = await get_ml_orchestrator()
        print("✅ ML models loaded successfully")
    except Exception as e:
        print(f"⚠️  WARNING: Failed to load ML models: {e}")
        print("   Continuing with mock predictions...")
    
    # Initialize mitigation engine
    try:
        from utils.mitigation_engine import get_mitigation_engine
        mitigation_engine = get_mitigation_engine()
        print("✅ Mitigation engine initialized")
    except Exception as e:
        print(f"⚠️  WARNING: Failed to initialize mitigation engine: {e}")
    
    # Debug: Verify Google OAuth configuration
    google_client_id = os.getenv("GOOGLE_CLIENT_ID")
    if google_client_id:
        print(f"✅ Google OAuth configured: {google_client_id[:20]}...")
    else:
        print("⚠️  WARNING: GOOGLE_CLIENT_ID not found in environment variables")
    
    yield
    
    # Shutdown
    await shutdown_scheduler()
    print("✅ Scheduler shutdown")


app = FastAPI(
    title="CCTV VAPT Dashboard",
    description="Automated Vulnerability Assessment & Penetration Testing for CCTV cameras and DVRs",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS - Updated for Google Identity Services
settings = get_settings()
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Add security headers for Google Identity Services
@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin-allow-popups"
    response.headers["Cross-Origin-Embedder-Policy"] = "unsafe-none"
    return response

# API routes
app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(auth_google.router, prefix=settings.api_prefix)
app.include_router(ai.router, prefix=settings.api_prefix)
app.include_router(analytics.router, prefix=settings.api_prefix)
app.include_router(cve.router, prefix=settings.api_prefix)
app.include_router(db_status.router, prefix=settings.api_prefix)
app.include_router(details.router, prefix=settings.api_prefix)
app.include_router(devices.router, prefix=settings.api_prefix)
app.include_router(discovery.router, prefix=settings.api_prefix)
app.include_router(exports.router, prefix=settings.api_prefix)
app.include_router(ml.router, prefix=settings.api_prefix)
app.include_router(reports.router, prefix=settings.api_prefix)
app.include_router(scans.router, prefix=settings.api_prefix)
app.include_router(scan_orchestration.router, prefix=settings.api_prefix)
app.include_router(schedules.router, prefix=settings.api_prefix)
app.include_router(scan_status.router, prefix=settings.api_prefix)
app.include_router(settings_api.router, prefix=settings.api_prefix)
app.include_router(websocket.router, prefix=settings.api_prefix)

# Import and register real network scan router
app.include_router(real_network_scan.router, prefix=settings.api_prefix)

# Import and register shodan router
app.include_router(shodan.router, prefix=settings.api_prefix)


@app.get("/")
async def root():
    return {"message": "CCTV VAPT Dashboard API", "version": "1.0.0"}
