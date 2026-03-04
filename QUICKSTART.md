# Quick Start Guide

Get your AI Knowledge Base up and running in 5 minutes!

## Prerequisites

- Docker and Docker Compose installed
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## Setup Steps

### 1. Navigate to Project Directory
```bash
cd ai-knowledge-base
```

### 2. Configure Environment
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# Required: OPENAI_API_KEY=your-api-key-here
# Optional: Modify other settings as needed
```

**Important:** At minimum, you must set:
- `OPENAI_API_KEY` - Your OpenAI API key
- `SECRET_KEY` - Generate with: `python -c "import secrets; print(secrets.token_urlsafe(32))"`

### 3. Start the Application
```bash
# Build and start all services
docker-compose up -d --build

# Wait for services to be healthy (about 30 seconds)
docker-compose ps
```

### 4. Run Database Migrations
```bash
docker-compose exec api alembic upgrade head
```

### 5. Verify Installation
```bash
# Check health endpoint
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","app_name":"AI Knowledge Base","version":"1.0.0","environment":"production"}
```

## Access the Application

- **API**: http://localhost:8000
- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **MinIO Console**: http://localhost:9001 (credentials: minioadmin/minioadmin)

## Quick Test

### 1. Register a User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "testpass123",
    "full_name": "Test User"
  }'
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login?email=test@example.com&password=testpass123"
```

Save the `access_token` from the response.

### 3. Upload a Document
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@/path/to/your/document.pdf"
```

### 4. Ask a Question
```bash
curl -X POST "http://localhost:8000/api/v1/chat/query" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is this document about?"
  }'
```

## Using the Interactive Docs

The easiest way to test the API is through the interactive documentation:

1. Open http://localhost:8000/docs in your browser
2. Click on "Authorize" button (top right)
3. Register a user via `/api/v1/auth/register`
4. Login via `/api/v1/auth/login` and copy the access token
5. Click "Authorize" again and paste the token
6. Now you can test all endpoints interactively!

## Common Commands

```bash
# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f api
docker-compose logs -f celery_worker

# Restart services
docker-compose restart

# Stop services
docker-compose down

# Stop and remove all data
docker-compose down -v

# Run tests
docker-compose exec api pytest tests/ -v
```

## Troubleshooting

### Services not starting?
```bash
# Check service status
docker-compose ps

# View logs for errors
docker-compose logs
```

### Database connection errors?
```bash
# Ensure PostgreSQL is healthy
docker-compose exec postgres pg_isready -U postgres

# Restart database
docker-compose restart postgres
```

### Document processing not working?
```bash
# Check Celery worker logs
docker-compose logs celery_worker

# Verify MinIO is accessible
curl http://localhost:9000/minio/health/live
```

### OpenAI API errors?
- Verify your API key is correct in `.env`
- Check you have credits in your OpenAI account
- Ensure no rate limits are hit

## Next Steps

1. **Read the full documentation**: See `README.md` for detailed information
2. **API Reference**: Check `API_DOCUMENTATION.md` for complete API details
3. **Deployment Guide**: See `DEPLOYMENT.md` for production deployment
4. **Customize settings**: Edit `.env` to adjust chunk sizes, model settings, etc.

## Architecture Overview

```
┌─────────────┐
│   FastAPI   │ ← Main API Server
└──────┬──────┘
       │
       ├─────→ PostgreSQL (User data, documents, chat history)
       ├─────→ Qdrant (Vector embeddings)
       ├─────→ Redis (Cache & Celery broker)
       ├─────→ MinIO (File storage)
       └─────→ Celery (Background document processing)
                  │
                  └─────→ OpenAI API (Embeddings & LLM)
```

## Features Included

✅ User authentication (JWT)
✅ Document upload (PDF, DOCX, TXT)
✅ Automatic text extraction and chunking
✅ Vector embeddings generation
✅ Semantic search
✅ AI-powered Q&A with sources
✅ Chat history
✅ Multi-tenant isolation
✅ Background processing
✅ Docker deployment
✅ API documentation
✅ Health checks
✅ Logging and monitoring

## Support

- **Documentation**: Check README.md and other .md files
- **API Docs**: http://localhost:8000/docs
- **Logs**: `docker-compose logs -f`

Happy building! 🚀
