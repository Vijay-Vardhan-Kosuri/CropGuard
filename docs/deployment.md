# Local Development & Deployment Guide

## Localhost Setup (Without Docker)
1. **Backend**:
   - `cd backend`
   - `python -m ml_pipeline.train_all`
   - `python manage.py migrate`
   - `python manage.py seed_cropguard`
   - `python manage.py runserver 0.0.0.0:8000`
2. **Frontend**:
   - `cd frontend`
   - `npm.cmd install`
   - `npm.cmd run dev`

## Production Docker Compose (MySQL 8 + Redis + Celery)
1. Copy `.env.example` to `.env` and set strong `DJANGO_SECRET_KEY`, `DB_PASSWORD`, and `WEATHER_API_KEY`.
2. Run `docker compose up --build -d`.
3. Access frontend on port `5173` and backend API on port `8000`.
