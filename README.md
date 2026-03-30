# ZIGMAR Aircraft Inspection & Maintenance Platform

## AI-Powered Aircraft Inspection System
### ZIGMAR Sdn. Bhd. — Malaysia

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ZIGMAR Aircraft Inspection Platform              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────┐    ┌──────────┐    ┌──────────────────────────────┐  │
│  │  React    │    │  PWA     │    │    Nginx Reverse Proxy       │  │
│  │ Dashboard │◄──►│ Mobile  │◄──►│    Port 80 / 443             │  │
│  │ :3000     │    │ :3000   │    │    /api/* → :8000            │  │
│  └─────┬─────┘    └────┬────┘    │    /     → :3000             │  │
│        └───────┬───────┘         └──────────────────────────────┘  │
│                ▼                                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    FastAPI Backend :8000                      │  │
│  │  Auth │ Aircraft │ Inspection │ Maintenance │ Reports        │  │
│  │  Dashboard │ Workforce │ Upload                              │  │
│  └──────────┬───────────────────────┬───────────────────────────┘  │
│             │                       │                               │
│       ┌─────▼─────┐          ┌─────▼──────────────────────────┐   │
│       │  SQLite   │          │       AI Engine Layer           │   │
│       │  zigmar.db│          │  YOLOv8 │ Ollama LLM │ sklearn │   │
│       └───────────┘          └────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend API | Python + FastAPI |
| Database | SQLite → PostgreSQL |
| Frontend | React + Vite |
| Mobile | PWA |
| AI Vision | YOLOv8 (Ultralytics) |
| AI Text | Ollama (Mistral/Llama) |
| Predictive ML | scikit-learn |
| Reverse Proxy | Nginx |
| Remote Access | Tailscale / Cloudflare Tunnel |

## Quick Start

```bash
# 1. Backend
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 2. Frontend
cd frontend
npm install
npm run dev

# 3. Ollama (in separate terminal)
ollama pull mistral
ollama serve

# 4. Access
# Dashboard: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

## Development Phases

| Phase | Description | Status |
|-------|------------|--------|
| 1 | Backend Foundation | 🔨 |
| 2 | Inspection System | 🔨 |
| 3 | AI Defect Detection | 🔨 |
| 4 | Report Generation | 🔨 |
| 5 | Dashboard & PWA | 🔨 |
| 6 | Predictive Maintenance | 🔨 |
