# Testing & Quality Assurance Guide

## Backend (`pytest` + `pytest-django` + `pytest-cov`)
Run from `backend/`:
```powershell
python -m pytest --cov=apps --cov=ml_pipeline --cov-report=term-missing
```

## Frontend (`vitest` + React Testing Library)
Run from `frontend/`:
```powershell
npm.cmd run test
npm.cmd run typecheck
npm.cmd run build
```

## End-to-End (`playwright`)
With backend (`:8000`) and frontend (`:5173`) running:
```powershell
cd frontend
npx playwright test
```
