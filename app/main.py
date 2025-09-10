# main.py - FastAPI Application Entry Point
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import os
import time
import uuid

from app.core.config import settings
from app.core.database import db_config, create_tables, create_mongodb_indexes
from app.api.v1 import api_router
from app.models.auth_models import APIResponse

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.DEBUG and "DEBUG" or "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting up AI-Driven LMS...")
    
    try:
        # Initialize database connections
        db_config.initialize_all()
        
        # Create tables and indexes
        create_tables()
        create_mongodb_indexes()
        
        # Create upload directory
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        logger.info("Application startup completed successfully")
        
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI-Driven LMS...")
    db_config.close_all()
    logger.info("Application shutdown completed")

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-Driven Learning Management System with advanced ML capabilities",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security middleware
@app.middleware("http")
async def security_middleware(request: Request, call_next):
    """Custom security middleware"""
    start_time = time.time()
    
    # Generate request ID
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    # Process request
    try:
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # Log request
        process_time = time.time() - start_time
        logger.info(
            f"Request processed - "
            f"ID: {request_id}, "
            f"Method: {request.method}, "
            f"Path: {request.url.path}, "
            f"Status: {response.status_code}, "
            f"Time: {process_time:.3f}s"
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Request processing error - ID: {request_id}, Error: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Internal server error",
                "error_code": "INTERNAL_ERROR",
                "request_id": request_id
            },
            headers={"X-Request-ID": request_id}
        )

# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    request_id = getattr(request.state, "request_id", "unknown")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail,
            "error_code": f"HTTP_{exc.status_code}",
            "request_id": request_id
        },
        headers={"X-Request-ID": request_id}
    )

# Mount static files
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    """Root endpoint"""
    return APIResponse(
        success=True,
        message=f"Welcome to {settings.APP_NAME}",
        data={
            "version": settings.APP_VERSION,
            "status": "running"
        }
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    from app.core.database import check_postgres_health, check_mongodb_health, check_redis_health
    
    health_status = {
        "status": "healthy",
        "databases": {
            "postgres": check_postgres_health(),
            "mongodb": check_mongodb_health(),
            "redis": check_redis_health()
        }
    }
    
    # Check if any database is unhealthy
    if not all(health_status["databases"].values()):
        health_status["status"] = "unhealthy"
        raise HTTPException(status_code=503, detail=health_status)
    
    return APIResponse(
        success=True,
        message="Service is healthy",
        data=health_status
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )