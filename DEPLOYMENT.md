# Deployment Guide - Smart Campus Assistant

## 🚀 Production Deployment

This guide covers deploying the Smart Campus Assistant to production environments.

## 🏗️ Architecture Overview

```
Load Balancer
    ↓
    ├── Frontend (Nginx/React)
    ├── Backend (FastAPI/Uvicorn)
    ├── Database (PostgreSQL)
    ├── Cache (Redis)
    └── Vector DB (ChromaDB)
```

## 📋 Pre-deployment Checklist

- [ ] PostgreSQL 12+ installed and configured
- [ ] Redis server configured
- [ ] Python 3.10+ installed
- [ ] Node.js 18+ installed
- [ ] Docker and Docker Compose (optional)
- [ ] SSL certificates ready
- [ ] Environment variables configured
- [ ] Backup strategy in place
- [ ] Monitoring tools set up
- [ ] API keys obtained (Gemini API)

## 📊 Option 1: Docker Compose (Recommended)

### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+

### Steps

1. **Prepare environment:**
```bash
cp .env.example .env
# Edit .env with production values
```

2. **Build and run:**
```bash
docker-compose up -d
```

3. **Initialize database:**
```bash
docker-compose exec backend python -m app.core.database
```

4. **Load sample documents:**
```bash
docker-compose exec backend python -c "
from app.rag import get_rag_manager
import os

rag = get_rag_manager()
docs_dir = '/app/sample_docs'

for doc_file in os.listdir(docs_dir):
    if doc_file.endswith('.txt'):
        doc_type = 'academic' if 'academic' in doc_file else \
                   'event' if 'event' in doc_file else \
                   'club' if 'club' in doc_file else \
                   'hostel' if 'hostel' in doc_file else 'faq'
        
        rag.add_documents(
            os.path.join(docs_dir, doc_file),
            doc_type
        )
"
```

5. **Check services:**
```bash
docker-compose ps
```

## 🖥️ Option 2: Kubernetes

### Prerequisites
- kubectl configured
- Kubernetes cluster (1.24+)
- Helm 3.0+ (optional)

### Deployment manifests can be created with:
```bash
kubectl apply -f k8s/
```

### Key manifests to create:
- ConfigMap for environment variables
- Secrets for sensitive data
- Deployments for Backend and Frontend
- Services for internal communication
- Ingress for external access
- PersistentVolumes for data

## 🖥️ Option 3: Traditional Server

### Backend Setup

1. **SSH into server:**
```bash
ssh user@server-ip
```

2. **Install dependencies:**
```bash
sudo apt-get update
sudo apt-get install python3.10 python3-pip python3-venv postgresql redis-server nginx
```

3. **Clone and setup:**
```bash
git clone <repository> smart-campus-assistant
cd smart-campus-assistant/backend

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

4. **Configure PostgreSQL:**
```bash
sudo -u postgres createdb smart_campus
sudo -u postgres createuser smart_campus_user
```

5. **Create Systemd service:**
```bash
sudo nano /etc/systemd/system/smart-campus-backend.service
```

```ini
[Unit]
Description=Smart Campus Assistant Backend
After=network.target postgresql.service

[Service]
Type=notify
User=www-data
WorkingDirectory=/var/www/smart-campus-assistant/backend
Environment="PATH=/var/www/smart-campus-assistant/backend/venv/bin"
ExecStart=/var/www/smart-campus-assistant/backend/venv/bin/uvicorn \
    app.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

6. **Enable and start:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable smart-campus-backend
sudo systemctl start smart-campus-backend
```

### Frontend Setup

1. **Build frontend:**
```bash
cd frontend
npm install
npm run build
```

2. **Configure Nginx:**
```bash
sudo nano /etc/nginx/sites-available/smart-campus
```

```nginx
upstream backend {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name campus.example.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name campus.example.com;
    
    ssl_certificate /etc/letsencrypt/live/campus.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/campus.example.com/privkey.pem;
    
    # Frontend
    location / {
        root /var/www/smart-campus-assistant/frontend/build;
        try_files $uri $uri/ /index.html;
    }
    
    # Backend API
    location /api {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Gzip
    gzip on;
    gzip_types text/plain text/css application/json application/javascript;
}
```

3. **Enable Nginx:**
```bash
sudo ln -s /etc/nginx/sites-available/smart-campus /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## 🔒 Security Hardening

### Environment Variables
```bash
# Use strong secret key
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")

# Use strong database password
POSTGRES_PASSWORD=$(openssl rand -base64 32)

# Store in secure location, never in git
```

### PostgreSQL Security
```sql
-- Create limited user
CREATE USER smart_campus WITH PASSWORD 'strong_password';
CREATE DATABASE smart_campus OWNER smart_campus;

-- Restrict permissions
GRANT CONNECT ON DATABASE smart_campus TO smart_campus;
GRANT USAGE ON SCHEMA public TO smart_campus;
GRANT ALL ON ALL TABLES IN SCHEMA public TO smart_campus;
```

### Firewall Configuration
```bash
# Allow only necessary ports
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### SSL/TLS Certificates
```bash
# Using Let's Encrypt
sudo apt-get install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d campus.example.com
```

## 📈 Performance Tuning

### PostgreSQL
```sql
-- Add to postgresql.conf
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
```

### Redis Caching
```python
# Enable Redis caching in settings
REDIS_URL=redis://localhost:6379/0
```

### Nginx Caching
```nginx
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=api_cache:10m;

location /api {
    proxy_cache api_cache;
    proxy_cache_valid 200 1h;
    proxy_cache_key "$scheme$request_method$host$request_uri";
}
```

## 📊 Monitoring & Logging

### Prometheus Metrics
```python
# Add to main.py
from prometheus_client import Counter, Histogram, make_wsgi_app

request_count = Counter('requests_total', 'Total requests')
request_duration = Histogram('request_duration_seconds', 'Request duration')
```

### ELK Stack (Elasticsearch, Logstash, Kibana)
```bash
# Configure logging to ELK
docker run -d --name elasticsearch docker.elastic.co/elasticsearch/elasticsearch:8.0.0
docker run -d --name kibana docker.elastic.co/kibana/kibana:8.0.0
```

### Application Logs
```python
import logging
from pythonjsonlogger import jsonlogger

logger = logging.getLogger()
logHandler = logging.FileHandler('app.log')
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger.addHandler(logHandler)
```

## 🔄 Backup & Recovery

### Database Backup
```bash
# Daily backup
0 2 * * * /usr/bin/pg_dump -U postgres smart_campus > /backups/smart_campus_$(date +\%Y\%m\%d).sql

# Store backups securely
gsutil -m cp /backups/*.sql gs://your-backup-bucket/
```

### Vector Store Backup
```bash
# ChromaDB backup
cp -r ./chroma_data /backups/chroma_data_$(date +%Y%m%d)

# Upload to cloud storage
aws s3 sync /backups/chroma_data s3://your-bucket/chroma_data
```

## 🚨 Health Checks

### API Health Endpoint
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": check_database(),
        "redis": check_redis(),
        "chroma": check_chroma()
    }
```

### Automated Monitoring
```bash
# Monitor endpoint every 5 minutes
*/5 * * * * curl -s http://localhost:8000/health || alert
```

## 📚 Scaling

### Horizontal Scaling
```yaml
# kubernetes/backend-deployment.yaml
replicas: 3
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 1
    maxUnavailable: 0
```

### Load Balancing
```nginx
upstream backend {
    least_conn;
    server backend1:8000 weight=5;
    server backend2:8000 weight=5;
    server backend3:8000 weight=5;
}
```

## 🆘 Troubleshooting

### Backend Issues
```bash
# Check logs
docker-compose logs -f backend

# Test connectivity
curl http://localhost:8000/health

# Database connection
PGPASSWORD=password psql -h localhost -U smart_campus -d smart_campus -c "SELECT 1"
```

### Frontend Issues
```bash
# Check frontend logs
docker-compose logs -f frontend

# Clear cache
npm cache clean --force

# Rebuild
npm run build
```

### Performance Issues
```bash
# Check database queries
SELECT query, calls, mean_time FROM pg_stat_statements ORDER BY mean_time DESC;

# Monitor connections
SELECT datname, count(*) FROM pg_stat_activity GROUP BY datname;
```

## 📋 Maintenance Schedule

- **Daily**: Database backups, log rotation
- **Weekly**: Security updates, performance analysis
- **Monthly**: Full system audit, capacity planning
- **Quarterly**: Disaster recovery testing
- **Annually**: Security assessment, infrastructure review

---

For additional support, refer to the main [README.md](../README.md)
