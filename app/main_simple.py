"""
Simplified local development version that works without external dependencies
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time
import os
import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Set environment variables for local development
os.environ['DATABASE_URL'] = 'sqlite+aiosqlite:///./local_dev.db'
os.environ['DEBUG'] = 'True'
os.environ['ENVIRONMENT'] = 'development'
os.environ['SECRET_KEY'] = 'local-dev-secret-key-not-for-production'
os.environ['OPENAI_API_KEY'] = 'your-openai-api-key-here'

from app.core.logging import log
from app.db.base import Base
from app.db.local_session import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("🚀 Starting simplified local development application...")
    
    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("local_storage", exist_ok=True)
    
    log.info("✅ Simplified application started successfully")
    log.info("📝 Note: Using SQLite database and basic functionality only")
    log.info("🔗 API available at: http://localhost:8080")
    log.info("📚 API docs at: http://localhost:8080/docs")
    
    yield
    
    log.info("🛑 Shutting down application...")
    await engine.dispose()
    log.info("✅ Application shutdown complete")


app = FastAPI(
    title="AI Knowledge Base (Simple Local Dev)",
    version="1.0.0",
    description="Simplified local development version - Basic functionality only",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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

# Create simple auth endpoints inline to avoid import issues
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.local_session import get_db
from app.schemas.user import UserCreate, User
from app.schemas.token import Token
from app.models.user import User as UserModel
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
)

auth_router = APIRouter()

@auth_router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(UserModel).filter(UserModel.email == user_in.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    result = await db.execute(
        select(UserModel).filter(UserModel.username == user_in.username)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    user = UserModel(
        email=user_in.email,
        username=user_in.username,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password)
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return user

@auth_router.post("/login", response_model=Token)
async def login(
    email: str,
    password: str,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(UserModel).filter(UserModel.email == email)
    )
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    access_token = create_access_token(data={"sub": user.id})
    refresh_token = create_refresh_token(data={"sub": user.id})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

app.include_router(auth_router, prefix="/api/v1/auth", tags=["authentication"])

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "app_name": "AI Knowledge Base",
        "version": "1.0.0",
        "environment": "simple_local_development",
        "database": "SQLite",
        "note": "Basic authentication and user management only"
    }

@app.get("/")
async def root():
    return {
        "message": "Welcome to AI Knowledge Base API - Simple Local Development",
        "docs": "/docs",
        "health": "/health",
        "available_endpoints": [
            "POST /api/v1/auth/register - Register user",
            "POST /api/v1/auth/login - Login user", 
            "GET /api/v1/users/me - Get current user"
        ],
        "note": "This is a simplified version with basic functionality only"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080, reload=True)
