#!/bin/bash
# scripts/backup.sh - Backup Script

set -e

echo "💾 RAG Document Chat Backup Script"
echo "=================================="

BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

echo "📁 Creating backup in: $BACKUP_DIR"

# Backup database
echo "💽 Backing up database..."
if [ -f "rag_chat.db" ]; then
    cp rag_chat.db "$BACKUP_DIR/"
    echo "✅ SQLite database backed up"
fi

# Backup uploads
echo "📄 Backing up uploaded documents..."
if [ -d "uploads" ]; then
    cp -r uploads "$BACKUP_DIR/"
    echo "✅ Uploads directory backed up"
fi

# Backup data
echo "📊 Backing up processed data..."
if [ -d "data" ]; then
    cp -r data "$BACKUP_DIR/"
    echo "✅ Data directory backed up"
fi

# Backup configuration
echo "⚙️ Backing up configuration..."
cp .env "$BACKUP_DIR/.env.backup" 2>/dev/null || echo "⚠️  .env file not found"
cp docker-compose*.yml "$BACKUP_DIR/" 2>/dev/null || echo "⚠️  Docker compose files not found"

# Create backup archive
echo "🗜️  Creating backup archive..."
tar -czf "$BACKUP_DIR.tar.gz" -C backups "$(basename $BACKUP_DIR)"
rm -rf "$BACKUP_DIR"

echo "✅ Backup completed: $BACKUP_DIR.tar.gz"
echo "📊 Backup size: $(du -h "$BACKUP_DIR.tar.gz" | cut -f1)"

#!/bin/bash
# scripts/health-check.sh - Health Monitoring Script

set -e

echo "🏥 RAG Document Chat Health Check"
echo "================================"

# Configuration
API_URL="http://localhost:8000"
FRONTEND_URL="http://localhost:8501"
SLACK_WEBHOOK=""  # Set your Slack webhook URL

# Function to send alert
send_alert() {
    local message="$1"
    echo "🚨 ALERT: $message"
    
    if [ -n "$SLACK_WEBHOOK" ]; then
        curl -X POST -H 'Content-type: application/json' \
             --data "{\"text\":\"🚨 RAG Chat Alert: $message\"}" \
             "$SLACK_WEBHOOK" &>/dev/null || true
    fi
}

# Check API health
echo "🔍 Checking API health..."
if ! curl -f "$API_URL/api/v1/health" &>/dev/null; then
    send_alert "API is down"
    exit 1
else
    echo "✅ API is healthy"
fi

# Check frontend
echo "🔍 Checking frontend..."
if ! curl -f "$FRONTEND_URL/_stcore/health" &>/dev/null; then
    send_alert "Frontend is down"
    exit 1
else
    echo "✅ Frontend is healthy"
fi

# Check disk space
echo "🔍 Checking disk space..."
DISK_USAGE=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -gt 90 ]; then
    send_alert "Disk space is low: ${DISK_USAGE}%"
fi

# Check memory usage
echo "🔍 Checking memory usage..."
MEMORY_USAGE=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
if [ "$MEMORY_USAGE" -gt 90 ]; then
    send_alert "Memory usage is high: ${MEMORY_USAGE}%"
fi

# Check container status
echo "🔍 Checking container status..."
if command -v docker &> /dev/null; then
    UNHEALTHY_CONTAINERS=$(docker ps --filter "health=unhealthy" --format "{{.Names}}" | wc -l)
    if [ "$UNHEALTHY_CONTAINERS" -gt 0 ]; then
        CONTAINER_NAMES=$(docker ps --filter "health=unhealthy" --format "{{.Names}}" | tr '\n' ', ')
        send_alert "Unhealthy containers: $CONTAINER_NAMES"
    fi
fi

echo "✅ All health checks passed!"