# RootPilot AI - Deployment Guide

Production deployment guide for RootPilot AI to various platforms.

## Table of Contents
- [Pre-Deployment Checklist](#pre-deployment-checklist)
- [Environment Configuration](#environment-configuration)
- [Heroku Deployment](#heroku-deployment)
- [AWS Deployment](#aws-deployment)
- [GCP Deployment](#gcp-deployment)
- [Production Best Practices](#production-best-practices)

## Pre-Deployment Checklist

- [ ] All tests passing
- [ ] Dependencies documented
- [ ] Environment variables set
- [ ] Security vulnerabilities fixed
- [ ] API rate limiting implemented
- [ ] Error handling complete
- [ ] Logging configured
- [ ] Database backups configured
- [ ] CDN setup
- [ ] SSL certificates ready
- [ ] Domain configured
- [ ] Analytics integrated
- [ ] Monitoring setup
- [ ] Incident response plan

## Environment Configuration

### Production .env

```bash
# Backend
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=generate_secure_key_here
OPENAI_API_KEY=your_production_key
DATABASE_URL=postgresql://user:pass@host/db
ALLOWED_ORIGINS=https://yourdomain.com
LOG_LEVEL=INFO
```

### Frontend Environment

```bash
VITE_API_URL=https://api.yourdomain.com
VITE_ENVIRONMENT=production
VITE_SENTRY_DSN=your_sentry_dsn
```

## Heroku Deployment

### Prerequisites

```bash
npm install -g heroku
heroku login
```

### Deploy Backend

```bash
# Create Heroku app
heroku create rootpilot-api

# Set environment variables
heroku config:set OPENAI_API_KEY=your_key -a rootpilot-api
heroku config:set FLASK_ENV=production -a rootpilot-api

# Deploy
cd backend
git push heroku main

# View logs
heroku logs --tail -a rootpilot-api
```

### Deploy Frontend

```bash
# Create frontend app
heroku create rootpilot-app

# Build and deploy
cd frontend
npm run build
git push heroku main

# Access app
heroku open -a rootpilot-app
```

### Heroku Procfile

**backend/Procfile**:
```
web: gunicorn app:app
```

**frontend/Procfile**:
```
web: npm run build && npm start
```

## AWS Deployment

### Using ECS + CloudFormation

#### Step 1: Prepare Docker Images

```bash
# Build images
docker build -f Dockerfile.backend -t rootpilot-backend:latest .
docker build -f Dockerfile.frontend -t rootpilot-frontend:latest .

# Push to ECR
aws ecr create-repository --repository-name rootpilot-backend
aws ecr create-repository --repository-name rootpilot-frontend

docker tag rootpilot-backend:latest <ACCOUNT>.dkr.ecr.<REGION>.amazonaws.com/rootpilot-backend:latest
docker push <ACCOUNT>.dkr.ecr.<REGION>.amazonaws.com/rootpilot-backend:latest

# Repeat for frontend
```

#### Step 2: Create RDS Database

```bash
aws rds create-db-instance \
  --db-instance-identifier rootpilot-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username admin \
  --master-user-password your_secure_password \
  --allocated-storage 20
```

#### Step 3: Create ECS Cluster

```bash
aws ecs create-cluster --cluster-name rootpilot
```

#### Step 4: Create Task Definitions

```bash
# Backend task
aws ecs register-task-definition --cli-input-json file://backend-task.json

# Frontend task
aws ecs register-task-definition --cli-input-json file://frontend-task.json
```

#### Step 5: Create Services

```bash
aws ecs create-service \
  --cluster rootpilot \
  --service-name rootpilot-backend \
  --task-definition rootpilot-backend:1 \
  --desired-count 2 \
  --launch-type EC2
```

### Using Lambda + API Gateway

```bash
# Zip function
zip -r backend.zip backend/

# Create function
aws lambda create-function \
  --function-name rootpilot-api \
  --runtime python3.11 \
  --role arn:aws:iam::ACCOUNT:role/service-role \
  --handler app.lambda_handler \
  --zip-file fileb://backend.zip

# Set environment variables
aws lambda update-function-configuration \
  --function-name rootpilot-api \
  --environment Variables={OPENAI_API_KEY=your_key}
```

## GCP Deployment

### Using Cloud Run

#### Backend Deployment

```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/rootpilot-backend

# Deploy
gcloud run deploy rootpilot-backend \
  --image gcr.io/PROJECT_ID/rootpilot-backend \
  --platform managed \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY=your_key
```

#### Frontend Deployment

```bash
# Build frontend
npm run build

# Deploy to Cloud Storage
gsutil -m cp -r frontend/dist/* gs://rootpilot-frontend/

# Set up CDN
gcloud compute backend-buckets create rootpilot-bucket \
  --gcs-bucket-name=rootpilot-frontend

gcloud compute backend-buckets add-iam-policy-binding rootpilot-bucket \
  --member=serviceAccount:my-sa@my-project.iam.gserviceaccount.com \
  --role=roles/compute.networkViewer
```

### Using Cloud SQL

```bash
# Create Cloud SQL instance
gcloud sql instances create rootpilot-db \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=us-central1

# Create database
gcloud sql databases create rootpilot \
  --instance=rootpilot-db
```

## Production Best Practices

### 1. Database Optimization

```python
# Use connection pooling
from sqlalchemy.pool import QueuePool

app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'poolclass': QueuePool,
    'pool_size': 10,
    'pool_recycle': 3600,
    'pool_pre_ping': True,
}
```

### 2. Caching

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@app.route('/api/metrics')
@cache.cached(timeout=60)
def get_metrics():
    return jsonify(metrics)
```

### 3. Rate Limiting

```python
from flask_limiter import Limiter

limiter = Limiter(app, key_func=get_remote_address)

@app.route('/api/incidents')
@limiter.limit("100/hour")
def get_incidents():
    return jsonify(incidents)
```

### 4. Error Handling & Logging

```python
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler('app.log', maxBytes=10MB, backupCount=10)
handler.setLevel(logging.INFO)
app.logger.addHandler(handler)

@app.errorhandler(500)
def handle_error(error):
    app.logger.error(f'Error: {error}')
    return jsonify({'status': 'error', 'message': 'Internal server error'}), 500
```

### 5. Frontend Optimization

```javascript
// Code splitting
import { lazy, Suspense } from 'react';

const Dashboard = lazy(() => import('./pages/Dashboard'));

<Suspense fallback={<Loading />}>
  <Dashboard />
</Suspense>

// Image optimization
import { lazy } from 'react';

// Service worker
navigator.serviceWorker.register('/sw.js');
```

### 6. CORS Configuration

```python
from flask_cors import CORS

CORS(app, resources={
    r"/api/*": {
        "origins": ["https://yourdomain.com"],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})
```

### 7. Security Headers

```python
@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response
```

### 8. API Versioning

```python
from flask import Blueprint

v1_bp = Blueprint('v1', __name__, url_prefix='/api/v1')

@v1_bp.route('/incidents')
def get_incidents():
    return jsonify(incidents)

app.register_blueprint(v1_bp)
```

### 9. Monitoring & Alerts

```python
# Sentry integration
import sentry_sdk

sentry_sdk.init(
    dsn="your_sentry_dsn",
    traces_sample_rate=0.1
)

# Prometheus metrics
from prometheus_flask_exporter import PrometheusMetrics

metrics = PrometheusMetrics(app)
```

### 10. Database Backups

```bash
# Automated backups with pg_dump
*/2 * * * * pg_dump dbname > /backups/backup-$(date +\%Y\%m\%d-\%H\%M\%S).sql

# AWS RDS automated backups
aws rds modify-db-instance \
  --db-instance-identifier rootpilot-db \
  --backup-retention-period 30 \
  --preferred-backup-window "03:00-04:00"
```

## Scaling Considerations

### Horizontal Scaling

```yaml
# Docker Compose scaling
services:
  backend:
    replicas: 3
  frontend:
    replicas: 2
```

### Load Balancing

```nginx
upstream backend {
  server backend1:5000;
  server backend2:5000;
  server backend3:5000;
}

server {
  listen 80;
  server_name api.yourdomain.com;
  
  location / {
    proxy_pass http://backend;
    proxy_set_header Host $host;
  }
}
```

### CDN Configuration

```javascript
// CloudFront distribution
// Cache control headers
Cache-Control: public, max-age=31536000  // Static assets
Cache-Control: public, max-age=3600      // HTML
Cache-Control: no-cache                  // API responses
```

## Monitoring

### Key Metrics

- API response time
- Error rate
- Database query time
- Memory usage
- CPU usage
- Active connections
- Request throughput

### Tools

- **Datadog** - APM & monitoring
- **New Relic** - Performance monitoring
- **Sentry** - Error tracking
- **CloudWatch** - AWS monitoring
- **Prometheus** - Metrics

## Disaster Recovery

### Backup Strategy

```bash
# Daily backups
0 2 * * * aws s3 sync /data s3://backups/$(date +\%Y\%m\%d)/

# Weekly full backup
0 3 * * 0 pg_dump dbname | gzip > /backups/full-$(date +\%Y\%m\%d).sql.gz
```

### Recovery Plan

1. Restore from latest backup
2. Verify data integrity
3. Run migrations if needed
4. Warm up caches
5. Smoke tests
6. Gradually route traffic

## Cost Optimization

- Use spot instances for non-critical workloads
- Implement auto-scaling based on metrics
- Cache aggressively
- Compress responses
- Use CDN for static content
- Monitor and optimize database queries
- Right-size instances

## Support

For deployment issues:
1. Check logs: `docker-compose logs -f`
2. Verify environment variables
3. Test API endpoints manually
4. Check firewall/security groups
5. Verify SSL certificates
6. Monitor error tracking (Sentry)

---

**Last Updated**: 2024
**Maintained By**: Engineering Team
