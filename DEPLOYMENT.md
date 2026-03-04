# Deployment Guide

This guide covers deploying the AI Knowledge Base application to production.

## Prerequisites

- Docker and Docker Compose installed
- Domain name (optional, for production)
- SSL certificate (for HTTPS)
- OpenAI API key

## Environment Setup

1. **Create environment file:**
```bash
cp .env.example .env
```

2. **Configure environment variables:**
Edit `.env` and set the following critical variables:
- `SECRET_KEY`: Generate a strong secret key
- `OPENAI_API_KEY`: Your OpenAI API key
- `DATABASE_URL`: PostgreSQL connection string
- `ENVIRONMENT`: Set to "production"
- `DEBUG`: Set to False

3. **Generate a secure secret key:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Docker Deployment

### Quick Start

1. **Build and start services:**
```bash
docker-compose up -d --build
```

2. **Run database migrations:**
```bash
docker-compose exec api alembic upgrade head
```

3. **Check service health:**
```bash
docker-compose ps
curl http://localhost:8000/health
```

### Production Deployment

1. **Use production docker-compose:**
Create `docker-compose.prod.yml`:
```yaml
version: '3.8'

services:
  api:
    restart: always
    environment:
      - ENVIRONMENT=production
      - DEBUG=False
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

2. **Deploy with production config:**
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## Cloud Deployment

### AWS ECS/Fargate

1. **Build and push Docker image:**
```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker build -t ai-knowledge-base .
docker tag ai-knowledge-base:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-knowledge-base:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-knowledge-base:latest
```

2. **Use managed services:**
- RDS for PostgreSQL
- ElastiCache for Redis
- S3 for file storage (instead of MinIO)
- Managed Qdrant Cloud or self-hosted

### Google Cloud Run

1. **Build and deploy:**
```bash
gcloud builds submit --tag gcr.io/PROJECT-ID/ai-knowledge-base
gcloud run deploy ai-knowledge-base --image gcr.io/PROJECT-ID/ai-knowledge-base --platform managed
```

### DigitalOcean App Platform

1. **Create app.yaml:**
```yaml
name: ai-knowledge-base
services:
  - name: api
    github:
      repo: your-username/ai-knowledge-base
      branch: main
    dockerfile_path: Dockerfile
    envs:
      - key: OPENAI_API_KEY
        scope: RUN_TIME
        type: SECRET
```

## Database Migrations

### Create new migration:
```bash
docker-compose exec api alembic revision --autogenerate -m "description"
```

### Apply migrations:
```bash
docker-compose exec api alembic upgrade head
```

### Rollback migration:
```bash
docker-compose exec api alembic downgrade -1
```

## Monitoring and Logging

### View logs:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f celery_worker
```

### Application logs:
Logs are stored in `logs/app.log` inside the container.

### Health checks:
```bash
curl http://localhost:8000/health
```

## Scaling

### Scale Celery workers:
```bash
docker-compose up -d --scale celery_worker=3
```

### Horizontal scaling:
Use a load balancer (nginx, HAProxy) to distribute traffic across multiple API instances.

## Backup and Recovery

### Database backup:
```bash
docker-compose exec postgres pg_dump -U postgres ai_knowledge_base > backup.sql
```

### Restore database:
```bash
docker-compose exec -T postgres psql -U postgres ai_knowledge_base < backup.sql
```

### Vector database backup:
```bash
docker-compose exec qdrant tar -czf /qdrant/storage/backup.tar.gz /qdrant/storage
```

## Security Checklist

- [ ] Change default passwords
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS/SSL
- [ ] Configure CORS properly
- [ ] Set up firewall rules
- [ ] Enable rate limiting
- [ ] Regular security updates
- [ ] Secure API keys in environment variables
- [ ] Use secrets management (AWS Secrets Manager, etc.)

## Performance Optimization

1. **Database indexing:** Already configured in models
2. **Connection pooling:** Configured in database settings
3. **Caching:** Redis caching enabled
4. **Async operations:** FastAPI async endpoints
5. **Background tasks:** Celery for heavy operations

## Troubleshooting

### API not starting:
```bash
docker-compose logs api
```

### Database connection issues:
```bash
docker-compose exec api python -c "from app.db.session import engine; print(engine)"
```

### Celery worker issues:
```bash
docker-compose logs celery_worker
```

### Vector search not working:
```bash
curl http://localhost:6333/health
```

## Maintenance

### Update dependencies:
```bash
pip install --upgrade -r requirements.txt
pip freeze > requirements.txt
```

### Clean up Docker:
```bash
docker system prune -a
docker volume prune
```

## Support

For issues and questions:
- Check logs: `docker-compose logs`
- Review health endpoint: `/health`
- Check service status: `docker-compose ps`
