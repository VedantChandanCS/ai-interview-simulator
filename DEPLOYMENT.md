# Deployment Guide

## Local Development Setup (Verified)

### Prerequisites
- Python 3.9+
- ffmpeg (for Whisper)
- Git

### Install ffmpeg
**Windows (Chocolatey)**:
```powershell
choco install ffmpeg
```

**Windows (Manual)**:
1. Download from https://ffmpeg.org/download.html
2. Extract and add to PATH

**macOS**:
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get install ffmpeg
```

### Set Up Local Environment
```powershell
# Clone and navigate
cd c:\Users\admin\OneDrive\Desktop\ai-interview-simulator

# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r backend/requirements.txt

# Start backend (Terminal 1)
cd backend
uvicorn app.main:app --reload --port 8000

# Start frontend (Terminal 2, from repo root)
python -m http.server 3000 --directory frontend

# Visit http://localhost:3000
```

---

## Docker Deployment

### Quick Start with Docker Compose
```bash
# From repo root
docker-compose up -d

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop
docker-compose down

# Clean up (remove volumes)
docker-compose down -v
```

Access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Build & Push to Registry
```bash
# Build backend image
docker build -t your-org/ai-interview-backend:latest backend

# Push to Docker Hub
docker tag your-org/ai-interview-backend:latest your-org/ai-interview-backend:0.1.0
docker push your-org/ai-interview-backend:latest
docker push your-org/ai-interview-backend:0.1.0

# Pull and run elsewhere
docker run -p 8000:8000 -v /data:/app/data your-org/ai-interview-backend:latest
```

---

## Cloud Deployment

### AWS (ECS + RDS)

1. **Create RDS PostgreSQL instance**:
```bash
aws rds create-db-instance \
  --db-instance-identifier interview-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username admin \
  --master-user-password SecurePassword123!
```

2. **Create S3 bucket for audio**:
```bash
aws s3 mb s3://ai-interview-audio
aws s3api put-bucket-versioning \
  --bucket ai-interview-audio \
  --versioning-configuration Status=Enabled
```

3. **Create ECR repository**:
```bash
aws ecr create-repository --repository-name ai-interview-backend
```

4. **Push image to ECR**:
```bash
aws ecr get-login-password | docker login --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com
docker tag ai-interview-backend:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-interview-backend:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-interview-backend:latest
```

5. **Deploy to ECS**:
Use AWS CloudFormation or create an ECS service manually with the ECR image, linking to RDS and S3.

### GCP (Cloud Run + Cloud SQL)

1. **Create Cloud SQL PostgreSQL instance**:
```bash
gcloud sql instances create interview-db \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=us-central1
```

2. **Create Cloud Storage bucket**:
```bash
gsutil mb gs://ai-interview-audio
gsutil versioning set on gs://ai-interview-audio
```

3. **Deploy to Cloud Run**:
```bash
gcloud run deploy ai-interview-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --memory 1Gi \
  --cpu 1 \
  --set-env-vars "DATABASE_URL=postgresql://..." \
  --allow-unauthenticated
```

4. **Deploy frontend to Cloud Storage**:
```bash
gsutil -m cp -r frontend/* gs://ai-interview-frontend/
gsutil defacl set public-read gs://ai-interview-frontend
```

### Azure (App Service + Database)

1. **Create resource group**:
```bash
az group create --name interview-rg --location eastus
```

2. **Create PostgreSQL server**:
```bash
az postgres server create \
  --resource-group interview-rg \
  --name interview-db \
  --admin-user dbadmin \
  --admin-password SecurePassword123! \
  --sku-name B_Gen5_1 \
  --storage-size 51200
```

3. **Create App Service**:
```bash
az appservice plan create \
  --name interview-plan \
  --resource-group interview-rg \
  --sku B1 --is-linux

az webapp create \
  --resource-group interview-rg \
  --plan interview-plan \
  --name ai-interview-backend \
  --runtime "PYTHON|3.11" \
  --deployment-type zip
```

4. **Deploy with Azure DevOps or direct zip**:
```bash
zip -r deploy.zip backend/ .azure/
az webapp deployment source config-zip \
  --resource-group interview-rg \
  --name ai-interview-backend \
  --src deploy.zip
```

---

## Kubernetes Deployment

### Prerequisites
- kubectl configured
- Helm (optional)
- Kubernetes cluster (GKE, EKS, AKS, or local)

### Deploy with kubectl

1. **Create ConfigMap for environment**:
```yaml
# configmap.yml
apiVersion: v1
kind: ConfigMap
metadata:
  name: interview-config
data:
  DATABASE_URL: "postgresql://user:password@postgres:5432/interview_db"
  WHISPER_MODEL: "base"
```

2. **Create Deployment**:
```yaml
# deployment.yml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: interview-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: interview-backend
  template:
    metadata:
      labels:
        app: interview-backend
    spec:
      containers:
      - name: backend
        image: your-registry/ai-interview-backend:0.1.0
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            configMapKeyRef:
              name: interview-config
              key: DATABASE_URL
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /api/health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
```

3. **Create Service**:
```yaml
# service.yml
apiVersion: v1
kind: Service
metadata:
  name: interview-backend
spec:
  selector:
    app: interview-backend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

4. **Deploy**:
```bash
kubectl apply -f configmap.yml
kubectl apply -f deployment.yml
kubectl apply -f service.yml

# Monitor
kubectl get pods
kubectl logs -f deployment/interview-backend
```

### Deploy with Helm
```bash
# Create Helm chart
helm create interview-backend

# Edit values.yaml and templates, then deploy
helm install interview-backend ./interview-backend

# Upgrade
helm upgrade interview-backend ./interview-backend
```

---

## Environment Variables

Create a `.env` file in the project root:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/interview_db

# AWS (if using S3)
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_S3_BUCKET=ai-interview-audio

# OpenAI (if using Whisper API)
OPENAI_API_KEY=...

# Backend
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
DEBUG=false

# Frontend
REACT_APP_API_URL=https://api.example.com
```

Load in Python:
```python
from dotenv import load_dotenv
import os

load_dotenv()
database_url = os.getenv("DATABASE_URL")
```

---

## Monitoring & Observability

### Prometheus Metrics
```python
from prometheus_client import Counter, Histogram, start_http_server

# Start metrics server on port 8001
start_http_server(8001)

interviews_total = Counter('interviews_total', 'Total interviews completed')
analysis_duration = Histogram('analysis_duration_seconds', 'Analysis duration in seconds')
```

Access metrics at `http://localhost:8001/metrics`

### Logging
```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info(f"Session {session_id} created")
logger.error(f"Analysis failed: {error}")
```

### APM (Application Performance Monitoring)
Example with Datadog:
```bash
pip install datadog
```

```python
from datadog import initialize, api

options = {'api_key': 'YOUR_API_KEY', 'app_key': 'YOUR_APP_KEY'}
initialize(**options)
```

---

## Testing in Production

### Health Check
```bash
curl http://localhost:8000/api/health
# Expected: {"status": "ok", "timestamp": "2026-01-07T12:00:00.000Z"}
```

### Create Test Session
```bash
curl -X POST http://localhost:8000/api/sessions \
  -H "Content-Type: application/json" \
  -d '{"interview_type": "technical", "question": "Tell me about yourself"}'
# Expected: {"session_id": "...", "created_at": "..."}
```

### Upload Sample Audio
```bash
# Create a dummy WAV file
python -c "
import wave, struct
with wave.open('test.wav', 'w') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(16000)
    f.writeframes(struct.pack('<h', 0) * 16000)
"

curl -X POST http://localhost:8000/api/sessions/test-session-id/upload \
  -F "file=@test.wav"
```

---

## Scaling Considerations

### Backend Scaling
- **Horizontal**: Deploy multiple instances behind a load balancer (ALB, NLB)
- **Vertical**: Increase CPU/memory allocation
- **Caching**: Add Redis for session/report caching
- **Async**: Use Celery workers for heavy STT/analysis tasks

### Database Scaling
- **Read replicas**: PostgreSQL streaming replication
- **Connection pooling**: PgBouncer for managing connections
- **Partitioning**: Partition sessions by user_id or date
- **Archival**: Move old sessions to cold storage

### Storage Scaling
- **S3**: AWS S3 with lifecycle policies (archive after 30 days)
- **CDN**: CloudFront for serving reports
- **Compression**: Gzip audio before storage

---

## Rollback Procedures

### Docker Compose
```bash
# Keep previous image
docker tag old-image old-image:backup

# Revert to previous version
docker-compose down
docker tag old-image:backup old-image
docker-compose up -d
```

### Kubernetes
```bash
# View rollout history
kubectl rollout history deployment/interview-backend

# Rollback to previous version
kubectl rollout undo deployment/interview-backend
kubectl rollout undo deployment/interview-backend --to-revision=2
```

### Database
```bash
# Backup before migration
pg_dump interview_db > backup.sql

# Restore if needed
psql interview_db < backup.sql
```

---

## Support & Troubleshooting

- Check logs: `docker-compose logs backend` or `kubectl logs pod-name`
- Debug API: Visit http://localhost:8000/docs for interactive API docs
- Test connectivity: `curl http://backend:8000/api/health`
- Database issues: `psql -h localhost -U admin -d interview_db -c "\dt"`

For persistent issues, open a GitHub issue or contact support@example.com.
