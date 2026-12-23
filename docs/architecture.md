# CropGuard Architecture

CropGuard follows a decoupled full-stack architecture:

- **Frontend (`frontend/`)**: React 18 + TypeScript + Vite + Tailwind CSS + TanStack Query + Recharts + Axios.
- **Backend (`backend/apps/`)**: Django + Django REST Framework + SimpleJWT + drf-spectacular + ReportLab.
- **ML Engineering (`backend/ml_pipeline/`)**: Isolated from web business logic; handles image preprocessing, plant-relevance filtering, 24-D feature extraction, disease classification (`CropGuard-LeafRF-v1`), and yield regression (`CropGuard-Yield-GradientBoostingRegressor`).
- **Database & Cache**: MySQL 8+ in production/Docker (`DB_ENGINE=mysql`) with SQLite fallback for local development; Redis + Celery for async/cached workloads.
