# CropGuard Database Schema

CropGuard uses a normalized relational schema (MySQL 8+ in production, SQLite in local dev/test) with UUID primary keys, foreign-key constraints, indexes, and soft-deletion (`is_deleted`, `deleted_at`) on core domain entities:

- **accounts**: `User`, `LoginHistory`, `UserSession`
- **rbac**: `Permission`, `Role`, `RoleGroup`, `UserRoleAssignment`
- **farms**: `Farm`, `Field`, `Crop`, `CropVariety`, `CropCycle`, `SoilRecord`, `IrrigationRecord`, `FieldInspection`
- **disease_detection**: `MLModelVersion`, `DiseaseCategory`, `CropImage`, `DiseasePrediction`, `ExpertReview`
- **recommendations**: `DiseaseKnowledgeBase`, `PreventiveRecommendation`
- **weather**: `WeatherRecord`, `WeatherAlert`
- **yield_prediction**: `YieldPredictionInput`, `YieldPrediction`
- **notifications**: `Notification`, `NotificationPreference`
- **knowledge**: `KnowledgeArticle`, `FAQItem`
- **audit**: `AuditLog`, `SystemSetting`
