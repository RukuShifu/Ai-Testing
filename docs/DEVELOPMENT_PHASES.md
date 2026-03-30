# Development Phases Roadmap

## Phase 1: Backend Foundation ✅

**Goal:** Core API with authentication and database

**Tasks:**
1. Setup FastAPI project structure
2. Configure SQLAlchemy + SQLite database
3. Define all ORM models (users, aircraft, inspections, etc.)
4. Implement JWT authentication with bcrypt
5. Create role-based access control (Admin/Manager/Technician)
6. Build user management endpoints (register, login, profile)
7. Test with Swagger UI at /docs

**Files:**
- `backend/app/config.py` — Environment configuration
- `backend/app/database.py` — Database engine/session
- `backend/app/models.py` — All SQLAlchemy models
- `backend/app/auth.py` — JWT + password utilities
- `backend/app/schemas.py` — Pydantic validation schemas
- `backend/app/main.py` — FastAPI app entry point
- `backend/app/routers/auth.py` — Auth endpoints

---

## Phase 2: Inspection System ✅

**Goal:** Full inspection lifecycle management

**Tasks:**
1. Aircraft CRUD endpoints
2. Inspection CRUD with status workflow (scheduled → in_progress → completed)
3. Photo upload with file validation
4. Maintenance job CRUD with priority/status tracking
5. Assign technicians to inspections

**Files:**
- `backend/app/routers/aircraft.py`
- `backend/app/routers/inspections.py`
- `backend/app/routers/maintenance.py`

---

## Phase 3: AI Defect Detection ✅

**Goal:** Automated defect detection using YOLOv8

**Tasks:**
1. YOLOv8 integration with Ultralytics library
2. Detection endpoint (upload photo → get bounding boxes)
3. Save detected defects to database
4. Severity estimation based on defect type
5. Custom model training pipeline

**Files:**
- `backend/app/ai/defect_detector.py`
- `backend/app/routers/ai_routes.py`
- `ai_training/train_yolo.py`

**Detection Classes:**
- seat_tear (class 0)
- seat_stain (class 1)
- scratch (class 2)
- damage (class 3)
- burn (class 4)

---

## Phase 4: Report Generation ✅

**Goal:** AI-generated inspection reports using local LLM

**Tasks:**
1. Ollama integration (Mistral/Llama)
2. Report prompt template with structured output
3. Report CRUD endpoints
4. Auto-generate from inspection + defect data
5. Parse LLM JSON responses

**Files:**
- `backend/app/ai/report_generator.py`
- `backend/app/routers/reports.py`

**Report Structure:**
- Summary
- Findings
- Recommendations
- Cost estimate (MYR)
- Repair priority

---

## Phase 5: Dashboard & PWA ✅

**Goal:** Management dashboard and technician mobile interface

**Tasks:**
1. React app with Vite
2. Authentication flow (login page, token management)
3. Dashboard with stats, charts (Recharts)
4. Aircraft management page
5. Inspection list + detail with photo viewer
6. Maintenance management page
7. Reports viewer
8. Technician mobile-first view (PWA)
9. Service worker for offline support

**Frontend Pages:**
- Login → Dashboard → Aircraft → Inspections → Maintenance → Reports
- Technician: Tasks → Inspection Detail → Camera → Upload → AI Scan

---

## Phase 6: Predictive Maintenance ✅

**Goal:** ML-powered maintenance prediction

**Tasks:**
1. Feature extraction from inspection history
2. RandomForest/GradientBoosting model training
3. Prediction endpoint (days until failure, risk score)
4. Heuristic fallback for insufficient data
5. Model retraining endpoint

**Files:**
- `backend/app/ai/predictive.py`
- `ai_training/train_predictive.py`

**Predicted Outputs:**
- Days until predicted failure
- Recommended inspection interval
- Risk score (0-1)
- Contributing factors

---

## Future Phases

### Phase 7: Enhanced Features
- PDF report export
- Email notifications
- Real-time WebSocket updates
- Advanced search & filtering

### Phase 8: Production Hardening
- PostgreSQL migration
- Redis caching
- Rate limiting
- Comprehensive logging
- Automated backups

### Phase 9: Multi-Tenant & Integration
- Multi-company support
- CAAM regulatory compliance
- Parts inventory management
- Financial reporting

### Phase 10: Advanced AI
- Video inspection analysis
- Multi-model ensemble detection
- Automated compliance checking
- IoT sensor integration
