"""
Local development version of main.py with mock services
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from app.core.local_config import get_local_settings
from app.core.logging import log
from app.api.v1.api import api_router
from app.db.base import Base
from app.db.session import engine
import time
import os

# Use local settings
settings = get_local_settings()

# Monkey patch services to use mock versions
def patch_services():
    """Replace real services with mock versions for local development"""
    import sys
    from app.services.mock_storage import mock_storage_service
    from app.services.mock_vector_store import mock_vector_store_service
    
    # Create mock modules to replace the real ones
    class MockStorageModule:
        storage_service = mock_storage_service
    
    class MockVectorStoreModule:
        vector_store_service = mock_vector_store_service
    
    # Replace the modules in sys.modules
    sys.modules['app.services.storage'] = MockStorageModule()
    sys.modules['app.services.vector_store'] = MockVectorStoreModule()
    
    log.info("🔧 Using mock services for local development")

@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("🚀 Starting up local development application...")
    
    # Patch services to use mock versions
    patch_services()
    
    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("local_storage", exist_ok=True)
    
    log.info("✅ Local development application started successfully")
    log.info("📝 Note: Using SQLite database and mock services")
    log.info("🔗 API available at: http://localhost:8000")
    log.info("📚 API docs at: http://localhost:8000/docs")
    
    yield
    
    log.info("🛑 Shutting down local development application...")
    await engine.dispose()
    log.info("✅ Application shutdown complete")


app = FastAPI(
    title=settings.APP_NAME + " (Local Dev)",
    version=settings.APP_VERSION,
    description="AI-powered Knowledge Base with RAG capabilities - Local Development Mode",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS.split(",") if settings.CORS_ALLOW_METHODS != "*" else ["*"],
    allow_headers=settings.CORS_ALLOW_HEADERS.split(",") if settings.CORS_ALLOW_HEADERS != "*" else ["*"],
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    log.error(f"Global exception handler caught: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error occurred"}
    )


app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "mode": "local_development",
        "database": "SQLite",
        "services": "Mock (Storage, Vector Store)"
    }


@app.get("/")
async def root():
    return {
        "message": "Welcome to AI Knowledge Base API - Local Development Mode",
        "docs": "/docs",
        "health": "/health",
        "note": "Using mock services and SQLite database for local development"
    }
