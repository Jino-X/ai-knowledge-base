# Production Deployment Guide

This guide covers deploying your AI Knowledge Base application to production environments.

## 🚀 Quick Deployment Options

### Option 1: Docker Compose (Recommended)
```bash
# 1. Copy production environment file
cp .env.prod .env

# 2. Update .env with your production values
# - Set SECRET_KEY to a secure random string
# - Add your OPENAI_API_KEY
# - Configure database credentials
# - Update CORS_ORIGINS with your domain

# 3. Deploy using the deployment script
./scripts/deploy.sh production
```

### Option 2: Cloud Platforms

#### Railway
1. Connect your GitHub repository to Railway
2. Set environment variables in Railway dashboard
3. Deploy automatically via GitHub integration

#### Render
1. Connect your GitHub repository to Render
2. Use the provided `render.yaml` configuration
3. Set environment variables in Render dashboard

#### Heroku
1. Install Heroku CLI
2. Create a new Heroku app
3. Set environment variables
4. Deploy using `git push heroku main`

#### Vercel (Serverless)
1. Install Vercel CLI
2. Configure `vercel.json`
3. Deploy with `vercel --prod`

## 🔧 Configuration

### Required Environment Variables

**Security (CRITICAL)**
```env
SECRET_KEY=your-super-secret-key-change-this-in-production
OPENAI_API_KEY=your-openai-api-key-here
```

**Database**
```env
DATABASE_URL=postgresql+asyncpg://user:pass@host:port/db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-secure-password
```

**External Services**
```env
REDIS_URL=redis://:password@host:port/0
QDRANT_URL=http://host:port
MINIO_ENDPOINT=host:port
MINIO_ACCESS_KEY=your-access-key
MINIO_SECRET_KEY=your-secret-key
```

**CORS (Update with your domain)**
```env
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### SSL/TLS Configuration

For production deployments with custom domains:

1. **Nginx with Let's Encrypt**
   ```bash
   # Install certbot
   sudo apt-get install certbot python3-certbot-nginx
   
   # Get SSL certificate
   sudo certbot --nginx -d yourdomain.com
   ```

2. **Update nginx.conf**
   - Replace `yourdomain.com` with your actual domain
   - Ensure SSL certificates are properly configured

## 🔒 Security Checklist

- [ ] Change default SECRET_KEY
- [ ] Use strong database passwords
- [ ] Enable HTTPS/SSL
- [ ] Configure proper CORS origins
- [ ] Set up rate limiting
- [ ] Enable security headers
- [ ] Use non-root Docker user
- [ ] Regularly update dependencies
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy

## 📊 Monitoring & Logging

### Health Checks
- API Health: `GET /health`
- Metrics: `GET /metrics` (if enabled)

### Log Files
- Application logs: `logs/app.log`
- Nginx logs: `logs/nginx/`
- Container logs: `docker-compose logs [service]`

### Monitoring Stack (Optional)
```bash
# Add to docker-compose.prod.yml for monitoring
# - Prometheus for metrics
# - Grafana for dashboards
# - AlertManager for alerts
```

## 🗄️ Database Management

### Migrations
```bash
# Run migrations
docker-compose exec api alembic upgrade head

# Create new migration
docker-compose exec api alembic revision --autogenerate -m "description"
```

### Backups
```bash
# Create backup
./scripts/backup.sh production

# Restore from backup
# Follow instructions in backup_info_*.txt file
```

## 🚦 CI/CD Pipeline

The repository includes GitHub Actions workflows:

1. **CI Pipeline** (`.github/workflows/ci.yml`)
   - Runs tests
   - Security scanning
   - Code linting
   - Builds Docker images

2. **Deployment Pipeline** (`.github/workflows/deploy.yml`)
   - Deploys to various platforms
   - Supports Railway, Render, Heroku, Vercel

### Required GitHub Secrets

```
DOCKER_USERNAME=your-docker-username
DOCKER_PASSWORD=your-docker-password
RAILWAY_TOKEN=your-railway-token (optional)
RENDER_SERVICE_ID=your-render-service-id (optional)
RENDER_API_KEY=your-render-api-key (optional)
HEROKU_API_KEY=your-heroku-api-key (optional)
HEROKU_APP_NAME=your-heroku-app-name (optional)
HEROKU_EMAIL=your-heroku-email (optional)
VERCEL_TOKEN=your-vercel-token (optional)
VERCEL_ORG_ID=your-vercel-org-id (optional)
VERCEL_PROJECT_ID=your-vercel-project-id (optional)
```

## 🐳 Kubernetes Deployment

For Kubernetes deployments, use the provided manifests in `k8s/`:

```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/deployment.yaml
```

## 🔧 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check DATABASE_URL format
   - Ensure database is accessible
   - Verify credentials

2. **OpenAI API Errors**
   - Verify OPENAI_API_KEY is set
   - Check API quota and billing
   - Ensure model names are correct

3. **Vector Store Issues**
   - Check Qdrant connection
   - Verify collection exists
   - Check vector dimensions match

4. **File Upload Issues**
   - Check MinIO/S3 configuration
   - Verify bucket exists and is accessible
   - Check file size limits

### Debug Commands

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs api
docker-compose logs postgres
docker-compose logs redis

# Access container shell
docker-compose exec api bash

# Test database connection
docker-compose exec api python -c "from app.db.session import engine; print('DB OK')"
```

## 📈 Performance Optimization

### Production Settings
- Set `DEBUG=False`
- Use connection pooling
- Enable Redis caching
- Configure proper worker counts
- Set resource limits

### Scaling
- Horizontal scaling: Increase API replicas
- Vertical scaling: Increase container resources
- Database: Use read replicas for heavy read workloads
- Caching: Implement Redis clustering

## 🔄 Updates & Maintenance

### Regular Maintenance
1. Update dependencies monthly
2. Monitor security advisories
3. Review and rotate secrets
4. Clean up old logs and backups
5. Monitor resource usage

### Update Process
```bash
# 1. Backup current deployment
./scripts/backup.sh production

# 2. Pull latest changes
git pull origin main

# 3. Update dependencies if needed
pip install -r requirements.txt

# 4. Run migrations
docker-compose exec api alembic upgrade head

# 5. Restart services
docker-compose restart api
```

## 📞 Support

For deployment issues:
1. Check this documentation
2. Review application logs
3. Check GitHub Issues
4. Create new issue with deployment details

---

**Remember**: Always test deployments in a staging environment before production!
