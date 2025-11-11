"""
Main FastAPI application entry point for Beacon backend.

This module initializes the FastAPI application with CORS middleware,
routers, and startup/shutdown events.
"""

import os
from dotenv import load_dotenv
# Load environment variables
load_dotenv(dotenv_path=".env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.routers import (
    analyze, benchmark, refactor, refactor_v2, history, quick_demo,
    auth, projects, dashboard, chat,
    benchmarks, skills, architecture, notifications, admin
)
from app.database.vector_store import VectorStore
from app.database.database import init_db
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Initialize vector store instance
vector_store_instance = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.

    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("Starting Beacon backend server...")

    # Initialize database
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")

    global vector_store_instance
    try:
        vector_store_instance = VectorStore()
        logger.info("Vector store initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize vector store: {e}")

    yield

    # Shutdown
    logger.info("Shutting down Beacon backend server...")
    if vector_store_instance:
        try:
            # Cleanup if needed
            logger.info("Vector store cleanup completed")
        except Exception as e:
            logger.error(f"Error during vector store cleanup: {e}")


# Initialize FastAPI app
app = FastAPI(
    title="Beacon API",
    description="AI-powered code refactoring and analysis platform",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
# Authentication
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])

# Dashboard features
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])

# Benchmarks and Performance
app.include_router(benchmarks.router, prefix="/api/benchmarks", tags=["benchmarks"])

# Skills and Career Development
app.include_router(skills.router, prefix="/api/skills", tags=["skills"])

# Architecture Visualization
app.include_router(architecture.router, prefix="/api/architecture", tags=["architecture"])

# Notifications
app.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])

# Admin and Utilities
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])

# Code analysis and refactoring (legacy)
app.include_router(analyze.router, prefix="/api/analyze", tags=["analyze"])
app.include_router(benchmark.router, prefix="/api/benchmark", tags=["benchmark"])
app.include_router(refactor.router, prefix="/api/refactor", tags=["refactor"])
app.include_router(refactor_v2.router, prefix="/api/refactor-v2", tags=["refactor-v2"])

# Quick demo mode (fast, no RAG)
app.include_router(quick_demo.router, prefix="/api/quick-demo", tags=["quick-demo"])

# History
app.include_router(history.router, prefix="/api/history", tags=["history"])


@app.get("/")
async def root():
    """
    Root endpoint for health check.

    Returns:
        dict: Welcome message and API status
    """
    return {
        "message": "Beacon API is running",
        "version": "1.0.0",
        "status": "healthy"
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring.

    Returns:
        dict: Health status of all services
    """
    health_status = {
        "status": "healthy",
        "services": {
            "api": "operational",
            "vector_store": "operational" if vector_store_instance else "unavailable"
        }
    }

    return health_status


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    reload = os.getenv("RELOAD", "True").lower() == "true"

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )
