# Future Scaling Guide

## 1. Database: SQLite → PostgreSQL

The platform uses SQLAlchemy ORM, making the database migration straightforward.

### Migration Steps

```bash
# 1. Install PostgreSQL driver
pip install psycopg2-binary

# 2. Update .env
DATABASE_URL=postgresql://zigmar_user:password@localhost:5432/zigmar_db

# 3. Create PostgreSQL database
sudo -u postgres createuser zigmar_user -P
sudo -u postgres createdb zigmar_db -O zigmar_user

# 4. Run Alembic migration (if configured) or let SQLAlchemy create tables
# The app auto-creates tables on startup via Base.metadata.create_all()

# 5. Migrate data (optional)
# Export SQLite: sqlite3 zigmar.db .dump > backup.sql
# Import to PostgreSQL with adaptation
```

### Code Changes Required
- **None** — SQLAlchemy ORM abstracts the database layer
- Only change `DATABASE_URL` in `.env`
- Remove `check_same_thread` connect arg (handled automatically in `database.py`)

### Benefits
- Concurrent access from multiple workers
- Better performance at scale
- Full ACID compliance
- Built-in backup/replication

---

## 2. GPU Server Scaling

### Single Machine → Dedicated GPU Server

```
Current:  [Backend + AI + Frontend] ← Single machine

Scaled:   [Backend + Frontend]  ←→  [GPU Server: YOLO + LLM]
```

### Implementation
1. Deploy AI models on a separate GPU machine
2. Expose AI inference as a microservice:
   ```python
   # gpu_server.py — run on GPU machine
   from fastapi import FastAPI
   from app.ai.defect_detector import detect_defects
   
   app = FastAPI()
   
   @app.post("/detect")
   def detect(image_path: str):
       return detect_defects(image_path)
   ```
3. Update backend to call GPU server API instead of local inference

### Hardware Recommendations

| Scale | GPU | RAM | Use |
|---|---|---|---|
| Small (1-10 users) | RTX 3060 8GB | 32GB | Current setup |
| Medium (10-50 users) | RTX 4090 24GB | 64GB | Faster inference |
| Large (50+ users) | A100 40GB | 128GB | Production grade |

---

## 3. Multiple User Scaling

### Current: Single Process
```
uvicorn app.main:app --workers 1
```

### Scaled: Multi-Worker
```bash
# Install gunicorn (Linux)
pip install gunicorn

# Run with multiple workers
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### With PostgreSQL, support 50+ concurrent users:
- 4-8 backend workers (CPU-bound)
- Connection pooling (SQLAlchemy default)
- Nginx load balancing across workers

### Caching Layer
```bash
pip install redis aioredis

# Add Redis caching for dashboard stats, AI results
# Cache invalidation on data updates
```

---

## 4. Cloud Hosting Migration

### AWS Deployment

```
┌─────────────────────────────────────────────────┐
│                       AWS                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│  │ ECS/EC2  │  │   RDS    │  │     S3       │  │
│  │ Backend  │  │PostgreSQL│  │ Photo Storage│  │
│  └────┬─────┘  └──────────┘  └──────────────┘  │
│       │                                         │
│  ┌────┴─────┐  ┌──────────┐  ┌──────────────┐  │
│  │   ALB    │  │ EC2 GPU  │  │  CloudFront  │  │
│  │  Load    │  │ AI Models│  │   Frontend   │  │
│  │ Balancer │  │          │  │     CDN      │  │
│  └──────────┘  └──────────┘  └──────────────┘  │
└─────────────────────────────────────────────────┘
```

### Service Mapping

| Local | Cloud Equivalent |
|---|---|
| SQLite | Amazon RDS (PostgreSQL) |
| Local file storage | Amazon S3 |
| Nginx | AWS ALB + CloudFront |
| Local GPU | EC2 p3/g4 instances |
| Ollama | Amazon Bedrock / SageMaker |
| Tailscale | AWS VPN |

### Docker Deployment

```dockerfile
# Backend Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.8'
services:
  backend:
    build: ./backend
    ports: ["8000:8000"]
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/zigmar
    depends_on: [db]
  
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: zigmar
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes: [pgdata:/var/lib/postgresql/data]
  
  frontend:
    build: ./frontend
    ports: ["3000:80"]

volumes:
  pgdata:
```

---

## 5. Microservices Architecture (Future)

```
API Gateway (Nginx/Kong)
  ├── Auth Service
  ├── Aircraft Service
  ├── Inspection Service
  ├── AI Detection Service (GPU)
  ├── Report Service (LLM)
  ├── Notification Service
  └── Analytics Service
```

Each service runs independently with its own database, communicating via REST or message queue (RabbitMQ/Redis).

---

## 6. Development Roadmap

### Phase 7: Enhanced Analytics
- Real-time dashboards with WebSocket updates
- Historical trend analysis
- Export reports to PDF

### Phase 8: Multi-Tenant Support
- Support multiple MRO companies
- Tenant isolation
- Custom branding per tenant

### Phase 9: Integration
- Integration with aviation regulatory systems (CAAM)
- EASA/FAA compliance reporting
- Parts inventory management
- Financial modules

### Phase 10: Advanced AI
- Multi-model ensemble for higher detection accuracy
- Video inspection analysis
- NLP-based technician note analysis
- Anomaly detection on sensor data
