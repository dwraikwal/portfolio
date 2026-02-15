# Deployment Guide

Complete guide for deploying the Indian Equity Portfolio Management System to production.

## Table of Contents

1. [Local Development](#local-development)
2. [Single Server Deployment](#single-server-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [Cloud Deployment](#cloud-deployment)
6. [Monitoring & Logging](#monitoring--logging)
7. [Troubleshooting](#troubleshooting)

## Local Development

### Prerequisites

- Python 3.10+
- pip or conda
- Git

### Setup Steps

```bash
# Clone repository
git clone https://github.com/yourusername/portfolio.git
cd portfolio

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create config directory
mkdir -p config
cp config/settings.yaml.example config/settings.yaml

# Create data directory
mkdir -p data/cache
```

### Running Services

**Terminal 1: API Server**
```bash
cd /workspaces/portfolio
source venv/bin/activate
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2: Streamlit Dashboard**
```bash
cd /workspaces/portfolio
source venv/bin/activate
streamlit run ui/app.py --server.port=8501
```

**Terminal 3: Data Update Scheduler (Optional)**
```bash
cd /workspaces/portfolio
source venv/bin/activate
python -m schedule.data_update_scheduler
```

### Access Points

- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- UI: http://localhost:8501

## Single Server Deployment

For production deployment on a single VPS or cloud instance.

### System Requirements

- **Compute**: 4 CPU cores minimum, 8+ recommended
- **Memory**: 8 GB minimum, 16+ recommended
- **Storage**: 50 GB SSD minimum
- **OS**: Ubuntu 20.04/22.04 LTS or equivalent
- **Bandwidth**: 10 Mbps minimum

### Installation Steps

#### 1. System Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install system dependencies
sudo apt install -y python3.10 python3.10-venv python3-pip \
                    git curl wget nginx postgresql postgresql-contrib \
                    supervisor redis-server

# Verify Python
python3 --version  # Should be 3.10+
```

#### 2. Application Setup

```bash
# Create application directory
sudo mkdir -p /opt/portfolio
sudo chown $USER:$USER /opt/portfolio
cd /opt/portfolio

# Clone repository
git clone https://github.com/yourusername/portfolio.git .

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

#### 3. Database Setup

```bash
# Create PostgreSQL database
sudo -u postgres psql << EOF
CREATE DATABASE portfolio_db;
CREATE USER portfolio_user WITH PASSWORD 'secure_password';
ALTER ROLE portfolio_user SET client_encoding TO 'utf8';
ALTER ROLE portfolio_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE portfolio_user SET default_transaction_deferrable TO on;
ALTER ROLE portfolio_user SET default_transaction_read_transactions TO 'off';
GRANT ALL PRIVILEGES ON DATABASE portfolio_db TO portfolio_user;
EOF

# Initialize database schema
source /opt/portfolio/venv/bin/activate
python -m alembic upgrade head
```

#### 4. Environment Configuration

```bash
# Create .env file
cat > /opt/portfolio/.env << EOF
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Database
DATABASE_URL=postgresql://portfolio_user:secure_password@localhost:5432/portfolio_db

# Cache
REDIS_URL=redis://localhost:6379/0

# API Keys
NSE_API_KEY=your_api_key
ALPHA_VANTAGE_KEY=your_api_key

# LLM Configuration
LLM_PROVIDER=anthropic  # or openai
LLM_MODEL=claude-3-haiku-20240307
LLM_API_KEY=your_api_key

# Environment
ENV=production
DEBUG=false
LOG_LEVEL=INFO
EOF

chmod 600 /opt/portfolio/.env
```

#### 5. Supervisor Configuration

Create Supervisor configs to manage services:

```bash
# Create supervisor config directory
sudo mkdir -p /etc/supervisor/conf.d

# API Service
sudo tee /etc/supervisor/conf.d/portfolio-api.conf > /dev/null << 'EOF'
[program:portfolio-api]
directory=/opt/portfolio
command=/opt/portfolio/venv/bin/gunicorn --workers 4 --bind 0.0.0.0:8000 --timeout 120 api.main:app
user=portfolio
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/portfolio/api.log
environment=PATH="/opt/portfolio/venv/bin",ENV="production"

[group:portfolio]
programs=portfolio-api,portfolio-worker
EOF

# Streamlit Service (if needed)
sudo tee /etc/supervisor/conf.d/portfolio-ui.conf > /dev/null << 'EOF'
[program:portfolio-ui]
directory=/opt/portfolio
command=/opt/portfolio/venv/bin/streamlit run ui/app.py --server.port 8501 --server.address 0.0.0.0
user=portfolio
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/portfolio/ui.log
environment=PATH="/opt/portfolio/venv/bin",ENV="production"
EOF

# Worker Service (optional)
sudo tee /etc/supervisor/conf.d/portfolio-worker.conf > /dev/null << 'EOF'
[program:portfolio-worker]
directory=/opt/portfolio
command=/opt/portfolio/venv/bin/celery -A schedule.tasks worker --loglevel=info
user=portfolio
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/portfolio/worker.log
environment=PATH="/opt/portfolio/venv/bin",ENV="production"
EOF

# Create portfolio user
sudo useradd -m -s /bin/bash portfolio
sudo chown -R portfolio:portfolio /opt/portfolio /var/log/portfolio

# Start services
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start all
```

#### 6. Nginx Reverse Proxy

```bash
# Create Nginx configuration
sudo tee /etc/nginx/sites-available/portfolio << 'EOF'
upstream portfolio_api {
    server 127.0.0.1:8000;
}

upstream portfolio_ui {
    server 127.0.0.1:8501;
}

server {
    listen 80;
    server_name yourdomain.com;
    
    client_max_body_size 100M;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # API endpoints
    location /api/ {
        proxy_pass http://portfolio_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_timeout 120s;
    }
    
    # Streamlit UI
    location / {
        proxy_pass http://portfolio_ui;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/portfolio /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 7. SSL Certificate (Let's Encrypt)

```bash
# Install certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain certificate
sudo certbot certonly --standalone -d yourdomain.com

# Auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

### Monitoring

```bash
# Supervisor status
sudo supervisorctl status

# Check logs
tail -f /var/log/portfolio/api.log
tail -f /var/log/portfolio/ui.log

# Monitor services
sudo systemctl status nginx
sudo systemctl status postgresql
sudo systemctl status redis-server
```

## Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose ports
EXPOSE 8000 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health').read()"

# Start script
COPY docker-entrypoint.sh /
RUN chmod +x /docker-entrypoint.sh
ENTRYPOINT ["/docker-entrypoint.sh"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      POSTGRES_DB: portfolio_db
      POSTGRES_USER: portfolio_user
      POSTGRES_PASSWORD: secure_password
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U portfolio_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  api:
    build: .
    command: uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 4
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://portfolio_user:secure_password@postgres:5432/portfolio_db
      REDIS_URL: redis://redis:6379/0
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - ./data:/app/data
    restart: always

  ui:
    build: .
    command: streamlit run ui/app.py --server.port 8501 --server.address 0.0.0.0
    ports:
      - "8501:8501"
    environment:
      DATABASE_URL: postgresql://portfolio_user:secure_password@postgres:5432/portfolio_db
      API_URL: http://api:8000
    depends_on:
      - api
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/nginx/certs:ro
    depends_on:
      - api
      - ui
    restart: always

volumes:
  postgres_data:
```

### Build & Run

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (1.20+)
- kubectl CLI
- Docker images pushed to registry

### Deployment Manifests

Create deployment YAML files in `k8s/` directory:

```yaml
# k8s/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: portfolio

---

# k8s/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: portfolio-config
  namespace: portfolio
data:
  LOG_LEVEL: "INFO"
  ENV: "production"

---

# k8s/secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: portfolio-secrets
  namespace: portfolio
type: Opaque
data:
  database-url: cG9zdGdyZXM6Ly9wb3J0Zm9saW8tdXNlcjpwYXNzd29yZEBwb3N0Z3JlczpFXNDMyW==
  redis-url: cmVkaXM6Ly9yZWRpczozNjc5LzA=
  api-key: eW91cl9hcGlfa2V5

---

# k8s/postgres.yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: postgres
  namespace: portfolio
spec:
  serviceName: postgres
  replicas: 1
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        ports:
        - containerPort: 5432
        env:
        - name: POSTGRES_DB
          value: portfolio_db
        - name: POSTGRES_USER
          value: portfolio_user
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: portfolio-secrets
              key: postgres-password
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
        livenessProbe:
          exec:
            command:
            - /bin/sh
            - -c
            - pg_isready -U portfolio_user
          initialDelaySeconds: 30
          periodSeconds: 10
  volumeClaimTemplates:
  - metadata:
      name: postgres-storage
    spec:
      accessModes: [ "ReadWriteOnce" ]
      resources:
        requests:
          storage: 50Gi

---

# k8s/redis.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redis
  namespace: portfolio
spec:
  replicas: 1
  selector:
    matchLabels:
      app: redis
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
      - name: redis
        image: redis:7-alpine
        ports:
        - containerPort: 6379
        livenessProbe:
          exec:
            command:
            - redis-cli
            - ping
          initialDelaySeconds: 30
          periodSeconds: 10

---

# k8s/api-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: portfolio-api
  namespace: portfolio
spec:
  replicas: 3
  selector:
    matchLabels:
      app: portfolio-api
  template:
    metadata:
      labels:
        app: portfolio-api
    spec:
      containers:
      - name: api
        image: your-registry/portfolio-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: portfolio-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: portfolio-secrets
              key: redis-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5

---

# k8s/api-service.yaml
apiVersion: v1
kind: Service
metadata:
  name: portfolio-api
  namespace: portfolio
spec:
  selector:
    app: portfolio-api
  ports:
  - protocol: TCP
    port: 8000
    targetPort: 8000
  type: ClusterIP

---

# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: portfolio-ingress
  namespace: portfolio
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - yourdomain.com
    secretName: portfolio-tls
  rules:
  - host: yourdomain.com
    http:
      paths:
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: portfolio-api
            port:
              number: 8000
      - path: /
        pathType: Prefix
        backend:
          service:
            name: portfolio-ui
            port:
              number: 8501
```

### Deploy to Kubernetes

```bash
# Create namespace
kubectl apply -f k8s/namespace.yaml

# Create secrets and configmaps
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml

# Deploy services
kubectl apply -f k8s/

# Monitor deployment
kubectl get pods -n portfolio
kubectl logs -n portfolio -f deployment/portfolio-api
kubectl describe pod -n portfolio <pod-name>

# Port forwarding for testing
kubectl port-forward -n portfolio svc/portfolio-api 8000:8000
```

## Cloud Deployment

### AWS Deployment

#### Option 1: EC2 + RDS + ALB

```bash
# Launch EC2 instance
# - Ubuntu 22.04 LTS
# - t3.medium or larger
# - 50GB EBS volume
# - Security group allowing ports 22, 80, 443

# Connect and setup (same as Single Server above)
ssh -i key.pem ubuntu@instance-ip

# Create RDS PostgreSQL instance
# - db.t3.micro or larger
# - Multi-AZ for production
# - Backup retention: 30 days

# Create ElastiCache Redis cluster
# - cache.t3.micro or larger
# - Multi-AZ for production

# Create Application Load Balancer
# - Target group: EC2 instance port 80
# - Listener: HTTPS (port 443)
# - Certificate: ACM or imported
```

#### Option 2: ECS + Fargate + RDS

```bash
# Create ECS cluster
aws ecs create-cluster --cluster-name portfolio-prod

# Create task definition
# Update docker-compose with Fargate compatible settings

# Create services
aws ecs create-service \
  --cluster portfolio-prod \
  --service-name portfolio-api \
  --task-definition portfolio-api \
  --desired-count 3 \
  --launch-type FARGATE

# Monitor
aws ecs describe-services --cluster portfolio-prod --services portfolio-api
```

### Google Cloud Deployment

#### Option 1: Compute Engine + Cloud Run

```bash
# Deploy API on Cloud Run
gcloud run deploy portfolio-api \
  --image gcr.io/project-id/portfolio-api:latest \
  --platform managed \
  --region us-central1 \
  --memory 1Gi \
  --cpu 1 \
  --set-env-vars DATABASE_URL=...,REDIS_URL=... \
  --allow-unauthenticated

# Deploy UI on Compute Engine (using script or image)
```

#### Option 2: GKE (Google Kubernetes Engine)

```bash
# Create GKE cluster
gcloud container clusters create portfolio-prod \
  --zone us-central1-a \
  --num-nodes 3 \
  --machine-type n1-standard-4

# Deploy application
kubectl apply -f k8s/

# Expose service
kubectl expose deployment portfolio-api --type LoadBalancer
```

### Azure Deployment

```bash
# Create resource group
az group create --name portfolio-rg --location eastus

# Create App Service Plan
az appservice plan create \
  --name portfolio-plan \
  --resource-group portfolio-rg \
  --sku P1V2

# Create Web App
az webapp create \
  --resource-group portfolio-rg \
  --plan portfolio-plan \
  --name portfolio-app

# Configure deployment
az webapp up \
  --resource-group portfolio-rg \
  --name portfolio-app \
  --runtime "PYTHON|3.10"
```

## Monitoring & Logging

### Prometheus Metrics

Add to `api/main.py`:

```python
from prometheus_client import Counter, Histogram, start_http_server

# Metrics
request_count = Counter('portfolio_requests_total', 'Total requests', ['method', 'endpoint'])
request_duration = Histogram('portfolio_request_seconds', 'Request duration')

@app.middleware("http")
async def add_metrics(request: Request, call_next):
    start_time = time()
    response = await call_next(request)
    process_time = time() - start_time
    request_duration.observe(process_time)
    request_count.labels(method=request.method, endpoint=request.url.path).inc()
    return response
```

### ELK Stack (Elasticsearch, Logstash, Kibana)

```yaml
# docker-compose addition
elasticsearch:
  image: docker.elastic.co/elasticsearch/elasticsearch:8.0.0
  environment:
    - discovery.type=single-node
    - xpack.security.enabled=false
  ports:
    - "9200:9200"

kibana:
  image: docker.elastic.co/kibana/kibana:8.0.0
  ports:
    - "5601:5601"
  environment:
    - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
```

### Health Checks

```bash
# API health
curl http://localhost:8000/health

# Database health
curl http://localhost:8000/health/db

# Cache health
curl http://localhost:8000/health/cache
```

## Troubleshooting

### Common Issues

#### High CPU Usage

```bash
# Check processes
top -u portfolio

# Check slow queries
sudo -u postgres psql -d portfolio_db -c "SELECT * FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 5;"

# Kill slow query
SELECT pg_cancel_backend(pid);
```

#### Database Connection Errors

```bash
# Test connection
psql postgresql://portfolio_user:password@localhost:5432/portfolio_db

# Check connection limits
sudo -u postgres psql -c "SHOW max_connections;"
```

#### Memory Issues

```bash
# Check Redis memory
redis-cli info memory

# Clear cache if needed
redis-cli FLUSHDB

# Increase memory if needed
sudo sed -i 's/^# maxmemory.*/maxmemory 500mb/' /etc/redis/redis.conf
sudo systemctl restart redis-server
```

#### SSL Certificate Issues

```bash
# Check certificate expiration
sudo certbot certificates

# Renew certificate
sudo certbot renew --dry-run

# Force renewal
sudo certbot renew --force-renewal
```

## Backup & Recovery

### Database Backup

```bash
# Daily backup
0 2 * * * /opt/portfolio/scripts/backup_db.sh

# Backup script
#!/bin/bash
BACKUP_DIR="/backups/portfolio"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
pg_dump portfolio_db | gzip > $BACKUP_DIR/backup_$TIMESTAMP.sql.gz
```

### Restore Backup

```bash
# Restore database
gunzip < /backups/portfolio/backup_20260215.sql.gz | psql portfolio_db
```

---

For additional support, check logs and contact the development team.
