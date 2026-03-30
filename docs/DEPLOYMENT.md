# ZIGMAR Platform — Local Deployment Guide

Complete step-by-step instructions for deploying the ZIGMAR Aircraft Inspection Platform on a local machine.

## System Requirements

| Requirement | Minimum |
|---|---|
| RAM | 32 GB |
| GPU | NVIDIA 8 GB VRAM |
| Storage | 1 TB SSD |
| OS | Windows 10/11 or Ubuntu 22.04+ |
| Python | 3.11+ |
| Node.js | 18+ |

---

## Step 1: Install Prerequisites

### Windows

```powershell
# Install Python 3.11+ from python.org
# Install Node.js 18+ from nodejs.org
# Install Git from git-scm.com

# Verify installations
python --version
node --version
npm --version
git --version
```

### Install Ollama (Local LLM)

```powershell
# Download from https://ollama.ai
# Install and run
ollama pull mistral
# or
ollama pull llama3.1

# Verify
ollama list
```

### Install NVIDIA CUDA (for GPU AI)

```
# Download CUDA Toolkit from https://developer.nvidia.com/cuda-downloads
# Install cuDNN from https://developer.nvidia.com/cudnn
# Verify
nvidia-smi
```

---

## Step 2: Clone and Setup Backend

```powershell
cd E:\AI\zigmar-platform

# Create Python virtual environment
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# (Optional) Install CUDA-enabled PyTorch for GPU acceleration
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### Configure Environment

Edit `backend/.env` and change:
- `SECRET_KEY` — Set a strong random key for production
- `OLLAMA_MODEL` — Choose `mistral` or `llama3.1`

### Initialize Database

```powershell
# The database initializes automatically on first start
# Default users are created:
#   admin / zigmar2024
#   manager / zigmar2024
#   technician / zigmar2024
```

### Start Backend Server

```powershell
cd backend
venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# API will be at http://localhost:8000
# Docs at http://localhost:8000/docs
```

---

## Step 3: Setup Frontend

```powershell
cd frontend

# Install Node.js dependencies
npm install

# Start development server
npm run dev

# Dashboard at http://localhost:3000
```

### Build for Production

```powershell
# Build optimized static files
npm run build

# Preview production build
npm run preview
```

---

## Step 4: Start Ollama LLM

```powershell
# In a separate terminal
ollama serve

# Ollama runs on http://localhost:11434
# Test it:
curl http://localhost:11434/api/generate -d '{"model":"mistral","prompt":"Hello"}'
```

---

## Step 5: Setup AI Models

### Option A: Use Pretrained YOLOv8 (Quick Start)

The system falls back to `yolov8n.pt` (pretrained on COCO) if no custom model exists. Defect detection won't be aircraft-specific but the system will work.

### Option B: Train Custom Model

```powershell
cd ai_training

# 1. Setup dataset directories
python train_yolo.py --mode setup

# 2. Add labeled images to:
#    datasets/aircraft_defects/images/train/
#    datasets/aircraft_defects/labels/train/
#    (YOLO format: class_id center_x center_y width height)

# 3. Train (requires NVIDIA GPU)
python train_yolo.py --mode train

# 4. Model auto-copies to backend/ai_models/aircraft_defect.pt
```

### Train Predictive Model

```powershell
cd ai_training

# Generate synthetic data for development
python train_predictive.py --mode generate

# Train model
python train_predictive.py --mode train

# Model saved to backend/ai_models/predictive_model.pkl
```

---

## Step 6: Configure Nginx (Optional — Production)

### Windows

1. Download Nginx from https://nginx.org/en/download.html
2. Copy `nginx/zigmar.conf` content into `C:\nginx\conf\nginx.conf`
3. Start: `cd C:\nginx && start nginx`

### Linux

```bash
sudo apt install nginx
sudo cp nginx/zigmar.conf /etc/nginx/sites-available/zigmar
sudo ln -s /etc/nginx/sites-available/zigmar /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Access via http://localhost (port 80)
```

---

## Step 7: Enable Remote Access (Optional)

### Option A: Tailscale

```bash
# Install Tailscale from https://tailscale.com
tailscale up
# Access from any device on your Tailscale network
```

### Option B: Cloudflare Tunnel

```bash
# Install cloudflared
cloudflared tunnel --url http://localhost:80
# Provides a public URL like https://xxx.trycloudflare.com
```

---

## Quick Start Summary

Open 3 terminals and run:

**Terminal 1 — Backend:**
```powershell
cd E:\AI\zigmar-platform\backend
venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 — Frontend:**
```powershell
cd E:\AI\zigmar-platform\frontend
npm run dev
```

**Terminal 3 — Ollama:**
```powershell
ollama serve
```

**Access:**
- Dashboard: http://localhost:3000
- API Docs: http://localhost:8000/docs
- Login: admin / zigmar2024

---

## Default Login Credentials

| Username | Password | Role |
|---|---|---|
| admin | zigmar2024 | Admin |
| manager | zigmar2024 | Manager |
| technician | zigmar2024 | Technician |

⚠ **Change these passwords in production!**

---

## Troubleshooting

| Issue | Solution |
|---|---|
| Backend won't start | Check Python version (3.11+), reinstall requirements |
| CORS errors | Verify CORS_ORIGINS in .env matches frontend URL |
| Ollama connection refused | Start Ollama: `ollama serve` |
| YOLO model not found | System falls back to yolov8n.pt (pretrained) |
| Upload fails | Check UPLOAD_DIR exists and has write permissions |
| Database locked | Only one process should use SQLite. Restart backend |
