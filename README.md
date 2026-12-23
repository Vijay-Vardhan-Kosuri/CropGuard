# CropGuard — AI-Powered Agriculture Intelligence Platform

CropGuard is a full-stack, role-based agricultural intelligence platform designed for farmers, agricultural experts, field officers, research analysts, data analysts, and administrators.

## Core Modules
1. **Authentication & User Management** — JWT authentication, registration, password reset, password change, profile & photo management, login history, session management.
2. **8-Tier Role-Based Access Control (RBAC)** — Super Admin, Admin, Agricultural Expert, Farmer, Field Officer, Research Analyst, Data Analyst, Read-Only Auditor with granular module permissions and object-level isolation.
3. **Farm & Crop Management** — Multi-farm, multi-field, crop cycles, growth stages, soil records, irrigation logs, and field officer inspections.
4. **AI Plant Disease Detection** — Drag-and-drop image upload (JPG/PNG/WebP), 224x224 normalization, non-plant image detection, RandomForest ML classification across 10 crops / 26 classes, confidence scoring, uncertainty flagging, PDF diagnosis reports, and expert review workflow.
5. **Disease Knowledge Base & Preventive Recommendations** — Cultural, biological, and IPM guidance with explicit safety precautions, distinguishing AI-generated vs expert-verified recommendations.
6. **Weather Intelligence** — OpenWeatherMap / Open-Meteo integration with caching, explicit stale-data indicators, 5-day forecasts, and crop/stage-aware farming advisories.
7. **AI Crop Yield Prediction** — GradientBoosting regression pipeline predicting yield (kg/ha), total production, uncertainty range, influencing factors, and historical comparison.
8. **Role-Specific Dashboards** — Live database-backed KPIs and Recharts visualizations.
9. **Notifications & Alerts** — Category-filtered alerts with user preferences.
10. **Reports & Analytics** — Disease, yield, and farm reports with CSV & PDF export.
11. **Search & Knowledge Center** — Searchable disease reference library, cultivation guides, and FAQs.
12. **Audit Logs & System Administration** — Immutable activity trails and platform settings.

## Localhost Quick Start

### 1. Backend (Django + ML Pipeline)
```powershell
cd backend
python -m ml_pipeline.train_all
python manage.py migrate
python manage.py seed_cropguard
python manage.py runserver 0.0.0.0:8000
```

### 2. Frontend (React + TypeScript + Vite)
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173` in your browser.
API Swagger docs: `http://localhost:8000/api/docs/`.

### Seeded Role Accounts (Password: `CropGuard!2026`)
- `farmer@cropguard.local` (Farmer)
- `expert@cropguard.local` (Agricultural Expert)
- `officer@cropguard.local` (Field Officer)
- `admin@cropguard.local` (Admin)
- `superadmin@cropguard.local` (Super Admin)
- `researcher@cropguard.local` (Research Analyst)
- `analyst@cropguard.local` (Data Analyst)
- `auditor@cropguard.local` (Read-Only Auditor)

## Running Tests
```powershell
# Backend tests + coverage
cd backend
python -m pytest --cov=apps --cov=ml_pipeline --cov-report=term-missing

# Frontend tests
cd frontend
npm.cmd run test
```

## Docker Compose (MySQL 8 + Redis + Celery + Backend + Frontend)
```powershell
cp .env.example .env
docker compose up --build
```
