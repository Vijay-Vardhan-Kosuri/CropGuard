# Contributing to CropGuard

1. Branch from `main` using a descriptive feature branch (`feat/<topic>` or `fix/<topic>`). Do not create a `develop` branch.
2. Run backend tests (`python -m pytest --cov=apps --cov=ml_pipeline`) and linting (`ruff check`, `ruff format --check`).
3. Run frontend checks (`npm run lint`, `npm run typecheck`, `npm run test:coverage`, `npm run build`).
4. Open a pull request targeting `main` using `.github/PULL_REQUEST_TEMPLATE.md`.
