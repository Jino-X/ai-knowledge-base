#!/usr/bin/env python3
"""
Local development runner for AI Knowledge Base
This script runs the application with SQLite and simplified services for local testing
"""

import os
import sys
import asyncio
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Set environment file for local development
os.environ.setdefault('ENV_FILE', 'local_dev.env')

async def main():
    """Run the application locally"""
    import uvicorn
    from app.core.local_config import get_local_settings
    
    settings = get_local_settings()
    
    print("🚀 Starting AI Knowledge Base in local development mode...")
    print(f"📊 Environment: {settings.ENVIRONMENT}")
    print(f"🔗 API URL: http://{settings.HOST}:{settings.PORT}")
    print(f"📚 API Docs: http://{settings.HOST}:{settings.PORT}/docs")
    print(f"💾 Database: SQLite (local_dev.db)")
    print("⚠️  Note: Vector search and file storage are simplified for local testing")
    print()
    
    # Create logs directory
    os.makedirs("logs", exist_ok=True)
    
    # Run the server with local configuration
    uvicorn.run(
        "app.main_local:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )

if __name__ == "__main__":
    asyncio.run(main())
