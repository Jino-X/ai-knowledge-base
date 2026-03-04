#!/bin/bash

# AI Knowledge Base Backup Script
# Usage: ./scripts/backup.sh [environment]

set -e

ENVIRONMENT=${1:-production}
BACKUP_DIR="./backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Create backup directory
mkdir -p "$BACKUP_DIR"

print_status "🔄 Starting backup for $ENVIRONMENT environment..."

# Set compose file based on environment
if [ "$ENVIRONMENT" = "production" ]; then
    COMPOSE_FILE="docker-compose.prod.yml"
    ENV_FILE=".env.prod"
else
    COMPOSE_FILE="docker-compose.yml"
    ENV_FILE=".env"
fi

# Check if environment file exists
if [ ! -f "$ENV_FILE" ]; then
    print_error "Environment file $ENV_FILE not found!"
    exit 1
fi

source "$ENV_FILE"

# Backup PostgreSQL database
print_status "📦 Backing up PostgreSQL database..."
docker-compose -f "$COMPOSE_FILE" exec -T postgres pg_dump -U "${POSTGRES_USER:-postgres}" "${POSTGRES_DB:-ai_knowledge_base}" > "$BACKUP_DIR/postgres_backup_$TIMESTAMP.sql"

# Backup Qdrant data
print_status "📦 Backing up Qdrant vector database..."
docker-compose -f "$COMPOSE_FILE" exec -T qdrant tar -czf - /qdrant/storage > "$BACKUP_DIR/qdrant_backup_$TIMESTAMP.tar.gz"

# Backup MinIO data
print_status "📦 Backing up MinIO storage..."
docker-compose -f "$COMPOSE_FILE" exec -T minio tar -czf - /data > "$BACKUP_DIR/minio_backup_$TIMESTAMP.tar.gz"

# Backup Redis data (if needed)
print_status "📦 Backing up Redis data..."
docker-compose -f "$COMPOSE_FILE" exec -T redis redis-cli --rdb - > "$BACKUP_DIR/redis_backup_$TIMESTAMP.rdb"

# Create application backup info
print_status "📝 Creating backup metadata..."
cat > "$BACKUP_DIR/backup_info_$TIMESTAMP.txt" << EOF
Backup Information
==================
Date: $(date)
Environment: $ENVIRONMENT
Application Version: ${APP_VERSION:-unknown}
Git Commit: $(git rev-parse HEAD 2>/dev/null || echo "unknown")
Git Branch: $(git branch --show-current 2>/dev/null || echo "unknown")

Files included:
- postgres_backup_$TIMESTAMP.sql
- qdrant_backup_$TIMESTAMP.tar.gz
- minio_backup_$TIMESTAMP.tar.gz
- redis_backup_$TIMESTAMP.rdb

Restore commands:
- PostgreSQL: docker-compose exec -T postgres psql -U postgres -d ai_knowledge_base < postgres_backup_$TIMESTAMP.sql
- Qdrant: docker-compose exec -T qdrant tar -xzf - -C / < qdrant_backup_$TIMESTAMP.tar.gz
- MinIO: docker-compose exec -T minio tar -xzf - -C / < minio_backup_$TIMESTAMP.tar.gz
- Redis: docker-compose exec -T redis redis-cli --pipe < redis_backup_$TIMESTAMP.rdb
EOF

# Compress all backups
print_status "🗜️ Compressing backup files..."
tar -czf "$BACKUP_DIR/ai_kb_full_backup_$TIMESTAMP.tar.gz" -C "$BACKUP_DIR" \
    "postgres_backup_$TIMESTAMP.sql" \
    "qdrant_backup_$TIMESTAMP.tar.gz" \
    "minio_backup_$TIMESTAMP.tar.gz" \
    "redis_backup_$TIMESTAMP.rdb" \
    "backup_info_$TIMESTAMP.txt"

# Clean up individual files
rm -f "$BACKUP_DIR/postgres_backup_$TIMESTAMP.sql" \
      "$BACKUP_DIR/qdrant_backup_$TIMESTAMP.tar.gz" \
      "$BACKUP_DIR/minio_backup_$TIMESTAMP.tar.gz" \
      "$BACKUP_DIR/redis_backup_$TIMESTAMP.rdb" \
      "$BACKUP_DIR/backup_info_$TIMESTAMP.txt"

# Clean up old backups (keep last 7 days)
print_status "🧹 Cleaning up old backups..."
find "$BACKUP_DIR" -name "ai_kb_full_backup_*.tar.gz" -mtime +7 -delete

BACKUP_SIZE=$(du -h "$BACKUP_DIR/ai_kb_full_backup_$TIMESTAMP.tar.gz" | cut -f1)
print_status "✅ Backup completed successfully!"
print_status "📁 Backup file: $BACKUP_DIR/ai_kb_full_backup_$TIMESTAMP.tar.gz"
print_status "📊 Backup size: $BACKUP_SIZE"
