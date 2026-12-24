# CropGuard REST API Reference

Interactive OpenAPI/Swagger documentation is served at `/api/docs/` and the raw OpenAPI 3.0 schema at `/api/schema/`.

## Endpoint Groups (`/api/v1/`)
- **Health**: `GET /health/`
- **Auth & Users**: `/auth/register/`, `/auth/login/`, `/auth/logout/`, `/auth/profile/`, `/auth/change-password/`, `/auth/password-reset/`, `/auth/verify-email/`, `/auth/login-history/`, `/auth/sessions/`, `/users/`
- **RBAC**: `/roles/`, `/permissions/`, `/groups/`, `/users/{id}/assign-role/`
- **Farms & Crops**: `/farms/`, `/fields/`, `/crops/`, `/crop-varieties/`, `/crop-cycles/`, `/soil-records/`, `/irrigation-records/`, `/field-inspections/`
- **Disease Detection**: `/disease-detection/analyze/`, `/disease-detection/history/`, `/disease-detection/{id}/`, `/disease-detection/{id}/report/`, `/disease-detection/{id}/expert-review/`, `/disease-detection/model-status/`, `/ml-models/`
- **Recommendations**: `/recommendations/`, `/recommendations/{id}/approve/`, `/recommendations/{id}/reject/`, `/disease-knowledge/`
- **Weather**: `/weather/current/`, `/weather/forecast/`, `/weather/alerts/`, `/weather/history/`
- **Yield Prediction**: `/yield-prediction/predict/`, `/yield-prediction/history/`, `/yield-prediction/{id}/`
- **Analytics & Reports**: `/dashboard/`, `/reports/`, `/reports/disease/`, `/reports/yield/`, `/reports/export/`
- **Notifications**: `/notifications/`, `/notifications/{id}/read/`, `/notifications/mark-all-read/`, `/notifications/preferences/`
- **Knowledge & Audit**: `/knowledge/articles/`, `/knowledge/faqs/`, `/audit-logs/`, `/system-settings/`
