# GitHub Repository Setup Guide

Follow these steps to push your AI Knowledge Base to GitHub and set up automated deployments.

## 🔧 Initial Setup

### 1. Create GitHub Repository

1. Go to [GitHub](https://github.com) and sign in
2. Click "New repository" or go to https://github.com/new
3. Repository name: `ai-knowledge-base` (or your preferred name)
4. Description: `AI-powered Knowledge Base with RAG capabilities using FastAPI`
5. Set to **Public** (so anyone can access the deployed URL)
6. **DO NOT** initialize with README, .gitignore, or license (we already have these)
7. Click "Create repository"

### 2. Push Code to GitHub

```bash
# Navigate to your project directory
cd /Users/apple/Documents/FastAPI/ai-knowledge-base

# Initialize git repository (if not already done)
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: AI Knowledge Base with production deployment setup"

# Add GitHub remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/ai-knowledge-base.git

# Push to GitHub
git push -u origin main
```

### 3. Configure GitHub Secrets (for CI/CD)

Go to your repository → Settings → Secrets and variables → Actions

Add these secrets for automated deployments:

**Required for Docker Hub:**
- `DOCKER_USERNAME`: Your Docker Hub username
- `DOCKER_PASSWORD`: Your Docker Hub password/token

**Optional (choose your deployment platform):**

**For Railway:**
- `RAILWAY_TOKEN`: Get from Railway dashboard

**For Render:**
- `RENDER_SERVICE_ID`: Your Render service ID
- `RENDER_API_KEY`: Your Render API key

**For Heroku:**
- `HEROKU_API_KEY`: Your Heroku API key
- `HEROKU_APP_NAME`: Your Heroku app name
- `HEROKU_EMAIL`: Your Heroku account email

**For Vercel:**
- `VERCEL_TOKEN`: Your Vercel token
- `VERCEL_ORG_ID`: Your Vercel organization ID
- `VERCEL_PROJECT_ID`: Your Vercel project ID

## 🚀 Deployment Options

### Option 1: Railway (Recommended - Easy & Free Tier)

1. Go to [Railway](https://railway.app)
2. Sign up/login with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your `ai-knowledge-base` repository
5. Railway will automatically detect the `railway.json` configuration
6. Add environment variables in Railway dashboard:
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `SECRET_KEY`: Generate a secure random string
   - Other variables as needed
7. Deploy! Railway will provide a public URL

### Option 2: Render (Good Free Tier)

1. Go to [Render](https://render.com)
2. Sign up/login with GitHub
3. Click "New" → "Web Service"
4. Connect your GitHub repository
5. Render will detect the `render.yaml` configuration
6. Add environment variables in Render dashboard
7. Deploy! Render will provide a public URL

### Option 3: Heroku (Paid Platform)

1. Install [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli)
2. Login: `heroku login`
3. Create app: `heroku create your-app-name`
4. Set environment variables:
   ```bash
   heroku config:set OPENAI_API_KEY=your-key
   heroku config:set SECRET_KEY=your-secret-key
   # Add other variables...
   ```
5. Deploy: `git push heroku main`

### Option 4: Vercel (Serverless - Limited for this app)

1. Install [Vercel CLI](https://vercel.com/cli)
2. Login: `vercel login`
3. Deploy: `vercel --prod`
4. Configure environment variables in Vercel dashboard

**Note**: Vercel is serverless and may not support all features (like background tasks, file storage). Best for simple API deployments.

### Option 5: Self-Hosted (VPS/Cloud Server)

1. Get a VPS (DigitalOcean, Linode, AWS EC2, etc.)
2. Install Docker and Docker Compose
3. Clone your repository on the server
4. Copy `.env.prod` to `.env` and configure
5. Run: `./scripts/deploy.sh production`
6. Set up domain and SSL certificate

## 🔒 Security Configuration

### Environment Variables Setup

**Critical**: Never commit sensitive data to GitHub!

1. Copy `.env.prod` to `.env` on your deployment platform
2. Update these critical values:

```env
# Generate a secure secret key (32+ characters)
SECRET_KEY=your-super-secure-secret-key-here

# Your OpenAI API key
OPENAI_API_KEY=sk-your-openai-api-key

# Database credentials (use strong passwords)
POSTGRES_PASSWORD=your-secure-database-password
REDIS_PASSWORD=your-secure-redis-password

# MinIO credentials
MINIO_ACCESS_KEY=your-minio-access-key
MINIO_SECRET_KEY=your-minio-secret-key

# Update with your domain
CORS_ORIGINS=https://yourdomain.com,https://your-app.railway.app
```

### Generate Secure Keys

```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate database password
python -c "import secrets; print(secrets.token_urlsafe(16))"
```

## 🌐 Custom Domain Setup

### For Railway:
1. Go to your project settings
2. Add custom domain
3. Update DNS records as instructed
4. Railway handles SSL automatically

### For Render:
1. Go to service settings
2. Add custom domain
3. Update DNS records
4. Render handles SSL automatically

### For Self-Hosted:
1. Point domain to your server IP
2. Use Let's Encrypt for SSL:
   ```bash
   sudo certbot --nginx -d yourdomain.com
   ```

## 📊 Monitoring & Maintenance

### Health Checks
- API: `https://your-domain.com/health`
- Documentation: `https://your-domain.com/docs`

### Monitoring Setup
1. Set up uptime monitoring (UptimeRobot, Pingdom)
2. Configure log aggregation
3. Set up error tracking (Sentry)
4. Monitor resource usage

### Regular Updates
```bash
# Update dependencies
git pull origin main
./scripts/deploy.sh production

# Backup data
./scripts/backup.sh production
```

## 🎯 Next Steps After Deployment

1. **Test the deployment**:
   - Visit `/health` endpoint
   - Check `/docs` for API documentation
   - Test user registration and login
   - Upload a test document
   - Ask questions about the document

2. **Set up monitoring**:
   - Configure uptime monitoring
   - Set up error alerts
   - Monitor resource usage

3. **Configure backups**:
   - Set up automated backups
   - Test backup restoration
   - Store backups securely

4. **Security hardening**:
   - Review security headers
   - Set up rate limiting
   - Configure firewall rules
   - Regular security updates

## 🆘 Troubleshooting

### Common Issues:

1. **Build Failures**:
   - Check GitHub Actions logs
   - Verify Dockerfile syntax
   - Check dependency versions

2. **Environment Variable Issues**:
   - Verify all required variables are set
   - Check for typos in variable names
   - Ensure sensitive data is in secrets, not code

3. **Database Connection Issues**:
   - Check DATABASE_URL format
   - Verify database service is running
   - Check network connectivity

4. **OpenAI API Issues**:
   - Verify API key is correct
   - Check API quota and billing
   - Ensure model names are valid

### Getting Help:
1. Check deployment platform documentation
2. Review application logs
3. Check GitHub Issues
4. Create new issue with error details

---

**🎉 Congratulations!** Your AI Knowledge Base is now ready for production deployment with automated CI/CD pipelines!
