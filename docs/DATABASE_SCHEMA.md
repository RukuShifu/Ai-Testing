# ZIGMAR Platform — Database Schema Reference

## Entity Relationship Diagram

```
                    ┌─────────────┐
                    │    users    │
                    ├─────────────┤
                    │ id (PK)     │
                    │ username    │
                    │ email       │
                    │ hashed_pass │
                    │ full_name   │
                    │ role        │◄─── admin | manager | technician
                    │ is_active   │
                    │ phone       │
                    │ employee_id │
                    └──────┬──────┘
                           │
              ┌────────────┼─────────────┐
              │            │             │
              ▼            ▼             ▼
    ┌─────────────┐ ┌──────────────┐ ┌──────────────────┐
    │ inspections │ │maintenance   │ │    reports        │
    ├─────────────┤ │   _jobs      │ ├──────────────────┤
    │ id (PK)     │ ├──────────────┤ │ id (PK)          │
    │ aircraft_id │ │ id (PK)      │ │ inspection_id(FK)│
    │  (FK)       │ │ aircraft_id  │ │ generated_by(FK) │
    │ technician  │ │  (FK)        │ │ title            │
    │  _id (FK)   │ │ technician   │ │ summary          │
    │ type        │ │  _id (FK)    │ │ findings         │
    │ status      │ │ inspection   │ │ recommendations  │
    │ scheduled   │ │  _id (FK)    │ │ cost_estimate    │
    │ started_at  │ │ title        │ │ repair_priority  │
    │ completed_at│ │ description  │ │ ai_generated     │
    │ location    │ │ priority     │ │ llm_model_used   │
    │ notes       │ │ status       │ │ full_report_text │
    │ summary     │ │ est_hours    │ └──────────────────┘
    └──────┬──────┘ │ act_hours    │
           │        │ est_cost     │
    ┌──────┴──────┐ │ act_cost     │
    │ inspection  │ │ scheduled    │
    │  _photos    │ │ started_at   │
    ├─────────────┤ │ completed_at │
    │ id (PK)     │ │ parts_req    │
    │ inspection  │ │ notes        │
    │  _id (FK)   │ └──────────────┘
    │ file_path   │
    │ file_name   │        ┌─────────────┐
    │ file_size   │        │  aircraft   │
    │ area        │        ├─────────────┤
    │ notes       │        │ id (PK)     │
    │ ai_processed│        │ reg_number  │
    └──────┬──────┘        │ model       │
           │               │ manufacturer│
    ┌──────┴──────┐        │ year        │
    │  defects    │        │ owner       │
    ├─────────────┤        │ operator    │
    │ id (PK)     │        │ serial_no   │
    │ inspection  │        │ flight_hours│
    │  _id (FK)   │        │ last_insp   │
    │ photo_id(FK)│        │ next_insp   │
    │ defect_type │        │ status      │
    │ confidence  │        │ notes       │
    │ severity    │        └─────────────┘
    │ bbox_x/y/   │
    │  w/h        │
    │ model_ver   │
    │ detected_at │
    └─────────────┘
```

## Table Details

### users
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, AUTO |
| username | VARCHAR(50) | UNIQUE, NOT NULL |
| email | VARCHAR(100) | UNIQUE, NOT NULL |
| hashed_password | VARCHAR(255) | NOT NULL |
| full_name | VARCHAR(100) | NOT NULL |
| role | ENUM | admin/manager/technician |
| is_active | BOOLEAN | DEFAULT true |
| phone | VARCHAR(20) | NULLABLE |
| employee_id | VARCHAR(20) | UNIQUE, NULLABLE |
| created_at | DATETIME | DEFAULT NOW |
| updated_at | DATETIME | AUTO-UPDATE |

### aircraft
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, AUTO |
| registration_number | VARCHAR(20) | UNIQUE, NOT NULL |
| aircraft_model | VARCHAR(100) | NOT NULL |
| manufacturer | VARCHAR(100) | NOT NULL |
| year_manufactured | INTEGER | NULLABLE |
| owner | VARCHAR(100) | NOT NULL |
| operator | VARCHAR(100) | NULLABLE |
| serial_number | VARCHAR(50) | UNIQUE, NULLABLE |
| total_flight_hours | FLOAT | DEFAULT 0 |
| last_inspection_date | DATETIME | NULLABLE |
| next_inspection_due | DATETIME | NULLABLE |
| status | VARCHAR(20) | DEFAULT 'active' |
| notes | TEXT | NULLABLE |

### inspections
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, AUTO |
| aircraft_id | INTEGER | FK → aircraft.id |
| technician_id | INTEGER | FK → users.id |
| inspection_type | VARCHAR(50) | NOT NULL |
| status | ENUM | scheduled/in_progress/completed/cancelled |
| scheduled_date | DATETIME | NOT NULL |
| started_at | DATETIME | NULLABLE |
| completed_at | DATETIME | NULLABLE |
| location | VARCHAR(100) | NULLABLE |
| notes | TEXT | NULLABLE |
| summary | TEXT | NULLABLE |

### inspection_photos
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, AUTO |
| inspection_id | INTEGER | FK → inspections.id |
| file_path | VARCHAR(500) | NOT NULL |
| file_name | VARCHAR(255) | NOT NULL |
| file_size | INTEGER | NULLABLE |
| area_inspected | VARCHAR(100) | NULLABLE |
| notes | TEXT | NULLABLE |
| ai_processed | BOOLEAN | DEFAULT false |
| uploaded_at | DATETIME | DEFAULT NOW |

### defects
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, AUTO |
| inspection_id | INTEGER | FK → inspections.id |
| photo_id | INTEGER | FK → inspection_photos.id |
| defect_type | ENUM | seat_tear/seat_stain/scratch/damage/burn |
| confidence | FLOAT | NOT NULL |
| severity | VARCHAR(20) | DEFAULT 'medium' |
| description | TEXT | NULLABLE |
| bbox_x | FLOAT | Normalized 0-1 |
| bbox_y | FLOAT | Normalized 0-1 |
| bbox_width | FLOAT | Normalized 0-1 |
| bbox_height | FLOAT | Normalized 0-1 |
| model_version | VARCHAR(50) | NULLABLE |
| detected_at | DATETIME | DEFAULT NOW |

### maintenance_jobs
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, AUTO |
| aircraft_id | INTEGER | FK → aircraft.id |
| technician_id | INTEGER | FK → users.id |
| inspection_id | INTEGER | FK → inspections.id |
| title | VARCHAR(200) | NOT NULL |
| description | TEXT | NULLABLE |
| priority | ENUM | low/medium/high/critical |
| status | ENUM | pending/scheduled/in_progress/completed/cancelled |
| estimated_hours | FLOAT | NULLABLE |
| actual_hours | FLOAT | NULLABLE |
| estimated_cost | FLOAT | NULLABLE |
| actual_cost | FLOAT | NULLABLE |
| scheduled_date | DATETIME | NULLABLE |
| started_at | DATETIME | NULLABLE |
| completed_at | DATETIME | NULLABLE |
| parts_required | JSON | NULLABLE |
| notes | TEXT | NULLABLE |

### reports
| Column | Type | Constraints |
|---|---|---|
| id | INTEGER | PK, AUTO |
| inspection_id | INTEGER | FK → inspections.id, UNIQUE |
| generated_by | INTEGER | FK → users.id |
| title | VARCHAR(200) | NOT NULL |
| summary | TEXT | NULLABLE |
| findings | TEXT | NULLABLE |
| recommendations | TEXT | NULLABLE |
| cost_estimate | FLOAT | NULLABLE |
| repair_priority | VARCHAR(20) | NULLABLE |
| ai_generated | BOOLEAN | DEFAULT false |
| llm_model_used | VARCHAR(50) | NULLABLE |
| full_report_text | TEXT | NULLABLE |
