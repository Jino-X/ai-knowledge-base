# AI Knowledge Base (RAG System)

A production-ready AI-powered knowledge base system built with FastAPI that allows users to upload documents and ask questions about them using Retrieval-Augmented Generation (RAG).

## Features

- 📄 **Document Upload**: Support for PDF, DOCX, and TXT files
- 🤖 **AI-Powered Q&A**: Ask questions and get answers grounded in your documents
- 💬 **Chat History**: Maintain conversation context across sessions
- 👥 **Multi-Tenant**: Support for multiple users with isolated data
- 🔐 **Authentication**: JWT-based secure authentication
- 🚀 **Production Ready**: Docker, monitoring, logging, and error handling
- ⚡ **Async Processing**: Background tasks for document processing
- 🔍 **Vector Search**: Efficient semantic search using vector embeddings

## Tech Stack

- **Backend**: FastAPI, Python 3.11+
- **Database**: PostgreSQL (relational data)
- **Vector DB**: Qdrant (vector embeddings)
- **Cache**: Redis
- **Task Queue**: Celery
- **LLM**: OpenAI GPT-4 (configurable)
- **Embeddings**: OpenAI text-embedding-3-small
- **Storage**: MinIO (S3-compatible)
- **Containerization**: Docker & Docker Compose

## Project Structure

```
ai-knowledge-base/
├── app/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── endpoints/
│   │   │   │   ├── auth.py
│   │   │   │   ├── documents.py
│   │   │   │   ├── chat.py
│   │   │   │   └── users.py
│   │   │   └── api.py
│   │   └── deps.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── logging.py
│   ├── db/
│   │   ├── base.py
│   │   ├── session.py
│   │   └── init_db.py
│   ├── models/
│   │   ├── user.py
│   │   ├── document.py
│   │   └── chat.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── document.py
│   │   ├── chat.py
│   │   └── token.py
│   ├── services/
│   │   ├── document_processor.py
│   │   ├── vector_store.py
│   │   ├── rag_engine.py
│   │   ├── llm_service.py
│   │   └── storage.py
│   ├── tasks/
│   │   └── document_tasks.py
│   ├── utils/
│   │   ├── text_splitter.py
│   │   └── validators.py
│   └── main.py
├── tests/
├── alembic/
├── docker/
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- OpenAI API Key

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-knowledge-base
```

2. Create environment file:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key and other configurations
```

3. Start the services:
```bash
docker-compose up -d
```

4. Run database migrations:
```bash
docker-compose exec api alembic upgrade head
```

5. Access the application:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- MinIO Console: http://localhost:9001

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get JWT token
- `POST /api/v1/auth/refresh` - Refresh access token

### Documents
- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents` - List user's documents
- `GET /api/v1/documents/{id}` - Get document details
- `DELETE /api/v1/documents/{id}` - Delete document

### Chat
- `POST /api/v1/chat/query` - Ask a question
- `GET /api/v1/chat/history` - Get chat history
- `GET /api/v1/chat/conversations` - List conversations
- `DELETE /api/v1/chat/conversations/{id}` - Delete conversation

### Users
- `GET /api/v1/users/me` - Get current user
- `PUT /api/v1/users/me` - Update current user

## Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `OPENAI_API_KEY` - Your OpenAI API key
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `QDRANT_URL` - Qdrant vector database URL
- `MINIO_ENDPOINT` - MinIO endpoint
- `SECRET_KEY` - JWT secret key

## Development

### Running locally without Docker:

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start required services (PostgreSQL, Redis, Qdrant, MinIO)

3. Run migrations:
```bash
alembic upgrade head
```

4. Start the API:
```bash
uvicorn app.main:app --reload
```

5. Start Celery worker:
```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

## Testing

```bash
pytest tests/ -v
```

## Monitoring

- Application logs are stored in `logs/` directory
- Metrics endpoint: `/metrics`
- Health check: `/health`

## Security Features

- JWT-based authentication
- Password hashing with bcrypt
- Rate limiting
- CORS configuration
- SQL injection protection (SQLAlchemy ORM)
- File upload validation
- Multi-tenant data isolation

## Performance Optimizations

- Async I/O operations
- Connection pooling
- Redis caching
- Background task processing
- Efficient vector search
- Database indexing

## License

MIT License

## Support

For issues and questions, please open an issue on GitHub.
