"""
ZIGMAR Aircraft Inspection Platform - Main Application Entry Point

FastAPI application with all routes, middleware, and startup configuration.
"""

import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import engine, Base
from app.models import User, UserRole
from app.auth import get_password_hash
from app.database import SessionLocal

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def _seed_admin_user():
    """Create default admin user if none exists."""
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
        if not admin:
            admin_user = User(
                username="admin",
                email="admin@zigmar.com.my",
                full_name="System Administrator",
                hashed_password=get_password_hash("zigmar2024"),
                role=UserRole.ADMIN,
                employee_id="ZIGMAR-001",
            )
            db.add(admin_user)

            # Seed demo manager
            manager = User(
                username="manager",
                email="manager@zigmar.com.my",
                full_name="Ahmad bin Ibrahim",
                hashed_password=get_password_hash("zigmar2024"),
                role=UserRole.MANAGER,
                employee_id="ZIGMAR-002",
            )
            db.add(manager)

            # Seed demo technician
            tech = User(
                username="technician",
                email="tech@zigmar.com.my",
                full_name="Mohd Razif bin Hassan",
                hashed_password=get_password_hash("zigmar2024"),
                role=UserRole.TECHNICIAN,
                employee_id="ZIGMAR-003",
                phone="+60123456789",
            )
            db.add(tech)

            db.commit()
            logger.info("Default users created (admin/manager/technician - password: zigmar2024)")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")

    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")

    # Create upload directory
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs("./ai_models", exist_ok=True)

    # Seed default admin
    _seed_admin_user()

    yield

    # Shutdown
    logger.info("Shutting down ZIGMAR platform")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered aircraft inspection and maintenance management system for ZIGMAR Sdn. Bhd.",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded files
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# ── Register Routers ──────────────────────────────────────

from app.routers import auth, aircraft, inspections, maintenance, dashboard, reports, ai_routes

app.include_router(auth.router)
app.include_router(aircraft.router)
app.include_router(inspections.router)
app.include_router(maintenance.router)
app.include_router(dashboard.router)
app.include_router(reports.router)
app.include_router(ai_routes.router)


# ── Root Endpoint ─────────────────────────────────────────

@app.get("/")
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "company": "ZIGMAR Sdn. Bhd.",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
