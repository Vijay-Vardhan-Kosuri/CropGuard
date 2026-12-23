"""Complete 120-PR manifest for CropGuard across Phases 1-12."""
from dataclasses import dataclass


@dataclass(frozen=True)
class PRSpec:
    number: int
    phase: str
    title: str
    commit_message: str
    developer: int  # 1 or 2
    paths: tuple[str, ...] = ()

    @property
    def code(self) -> str:
        return f"{self.number:03d}"

    @property
    def branch_name(self) -> str:
        slug = (
            self.title.lower()
            .replace("&", "and")
            .replace("/", "-")
            .replace("–", "-")
        )
        cleaned = "".join(ch if ch.isalnum() or ch in (" ", "-") else "" for ch in slug)
        kebab = "-".join(cleaned.split())[:48].strip("-")
        return f"feat/pr-{self.code}-{kebab}"


RAW_PRS: list[tuple[int, str, str, str, tuple[str, ...]]] = [
    # Phase 1 – Project Foundation and Infrastructure (PR 001–010)
    (1, "Phase 1 – Project Foundation and Infrastructure", "Initialize CropGuard repository structure", "chore: initialize CropGuard project structure", (".gitignore",)),
    (2, "Phase 1 – Project Foundation and Infrastructure", "Configure Django backend foundation", "feat: configure Django backend foundation", ("backend/manage.py", "backend/requirements.txt", "backend/config/__init__.py", "backend/config/wsgi.py", "backend/config/asgi.py", "backend/config/urls.py")),
    (3, "Phase 1 – Project Foundation and Infrastructure", "Initialize React TypeScript frontend", "feat: initialize React TypeScript frontend", ("frontend/package.json", "frontend/tsconfig.json", "frontend/vite.config.ts", "frontend/index.html", "frontend/src/main.tsx", "frontend/src/App.tsx")),
    (4, "Phase 1 – Project Foundation and Infrastructure", "Configure MySQL database connectivity", "feat: configure MySQL database connectivity", ("backend/config/settings/base.py", "backend/config/settings/production.py")),
    (5, "Phase 1 – Project Foundation and Infrastructure", "Add Redis and Celery infrastructure", "feat: integrate Redis and Celery infrastructure", ("backend/config/celery.py", "backend/config/settings/development.py")),
    (6, "Phase 1 – Project Foundation and Infrastructure", "Configure environment variable management", "chore: add environment configuration management", (".env.example", "backend/config/settings/testing.py")),
    (7, "Phase 1 – Project Foundation and Infrastructure", "Add Docker development environment", "build: add Docker development environment", ("docker-compose.yml", "backend/Dockerfile", "frontend/Dockerfile")),
    (8, "Phase 1 – Project Foundation and Infrastructure", "Configure GitHub Actions CI workflow", "ci: add initial GitHub Actions workflow", (".github/workflows/ci.yml", ".github/workflows/backend-tests.yml", ".github/workflows/frontend-tests.yml", ".github/PULL_REQUEST_TEMPLATE.md")),
    (9, "Phase 1 – Project Foundation and Infrastructure", "Add backend and frontend linting", "ci: configure backend and frontend linting", (".github/workflows/code-quality.yml", ".github/workflows/security-scan.yml", "backend/pyproject.toml")),
    (10, "Phase 1 – Project Foundation and Infrastructure", "Create initial project documentation", "docs: add CropGuard project documentation", ("README.md", "docs/architecture.md")),

    # Phase 2 – Authentication and User Management (PR 011–020)
    (11, "Phase 2 – Authentication and User Management", "Implement custom user model", "feat: implement custom user model", ("backend/apps/accounts/__init__.py", "backend/apps/accounts/apps.py", "backend/apps/accounts/models.py")),
    (12, "Phase 2 – Authentication and User Management", "Add farmer registration workflow", "feat: add farmer registration workflow", ("backend/apps/accounts/serializers.py", "frontend/src/pages/RegisterPage.tsx")),
    (13, "Phase 2 – Authentication and User Management", "Implement secure login and logout", "feat: implement secure authentication endpoints", ("backend/apps/accounts/urls.py", "frontend/src/pages/LoginPage.tsx")),
    (14, "Phase 2 – Authentication and User Management", "Add password reset functionality", "feat: add password reset workflow", ("backend/apps/accounts/views.py",)),
    (15, "Phase 2 – Authentication and User Management", "Implement email verification", "feat: implement email verification", ("backend/tests/api/test_auth_email_verify_api.py",)),
    (16, "Phase 2 – Authentication and User Management", "Add user profile management", "feat: add user profile management", ("frontend/src/pages/ProfilePage.tsx",)),
    (17, "Phase 2 – Authentication and User Management", "Implement profile photograph uploads", "feat: support profile photograph uploads", ("backend/tests/api/test_auth_profile_photo_api.py",)),
    (18, "Phase 2 – Authentication and User Management", "Add account activation and deactivation", "feat: manage user account status", ("backend/tests/api/test_admin_users_api.py",)),
    (19, "Phase 2 – Authentication and User Management", "Implement login history tracking", "feat: track user authentication history", ("backend/tests/unit/test_accounts_login_history.py", "backend/tests/api/test_auth_sessions.py")),
    (20, "Phase 2 – Authentication and User Management", "Add authentication frontend integration", "feat: integrate authentication with frontend", ("frontend/src/api/client.ts", "frontend/src/api/services.ts", "frontend/src/context/AuthContext.tsx")),

    # Phase 3 – RBAC and Authorization (PR 021–030)
    (21, "Phase 3 – RBAC and Authorization", "Create role and permission database models", "feat: add role and permission models", ("backend/apps/rbac/__init__.py", "backend/apps/rbac/apps.py", "backend/apps/rbac/models.py")),
    (22, "Phase 3 – RBAC and Authorization", "Implement Super Admin role", "feat: implement Super Admin authorization", ("backend/apps/rbac/definitions.py", "backend/tests/rbac/test_role_super_admin.py")),
    (23, "Phase 3 – RBAC and Authorization", "Add administrator role management", "feat: add administrator role management", ("backend/apps/rbac/serializers.py", "backend/apps/rbac/views.py", "backend/apps/rbac/urls.py")),
    (24, "Phase 3 – RBAC and Authorization", "Implement agricultural expert permissions", "feat: configure agricultural expert permissions", ("backend/tests/rbac/test_role_expert.py",)),
    (25, "Phase 3 – RBAC and Authorization", "Implement farmer permissions", "feat: configure farmer permissions", ("backend/tests/rbac/test_role_farmer.py",)),
    (26, "Phase 3 – RBAC and Authorization", "Add field officer and analyst roles", "feat: implement field officer and analyst roles", ("backend/tests/rbac/test_role_field_officer.py", "backend/tests/rbac/test_role_research_analyst.py", "backend/tests/rbac/test_role_data_analyst.py")),
    (27, "Phase 3 – RBAC and Authorization", "Implement read-only auditor permissions", "feat: add read-only auditor permissions", ("backend/tests/rbac/test_role_auditor.py",)),
    (28, "Phase 3 – RBAC and Authorization", "Add backend permission middleware", "feat: enforce backend permission checks", ("backend/apps/rbac/permissions.py",)),
    (29, "Phase 3 – RBAC and Authorization", "Implement role-protected frontend routes", "feat: protect frontend routes by role", ("frontend/src/components/ProtectedRoute.tsx", "frontend/src/components/Layout.tsx", "frontend/src/pages/AdminUsersPage.tsx")),
    (30, "Phase 3 – RBAC and Authorization", "Add RBAC audit and authorization tests", "test: cover RBAC permissions and access boundaries", ("backend/tests/rbac/test_privilege_escalation.py", "docs/rbac.md")),

    # Phase 4 – Farm, Field and Crop Management (PR 031–040)
    (31, "Phase 4 – Farm, Field and Crop Management", "Create farm management database models", "feat: add farm management models", ("backend/apps/farms/__init__.py", "backend/apps/farms/apps.py", "backend/apps/farms/models.py")),
    (32, "Phase 4 – Farm, Field and Crop Management", "Implement farm registration APIs", "feat: implement farm registration endpoints", ("backend/apps/farms/serializers.py", "backend/apps/farms/urls.py")),
    (33, "Phase 4 – Farm, Field and Crop Management", "Add farm editing and deletion workflows", "feat: manage farm records", ("backend/apps/farms/views.py", "backend/tests/api/test_farms_api.py")),
    (34, "Phase 4 – Farm, Field and Crop Management", "Implement field management", "feat: add field management functionality", ("backend/tests/api/test_fields_and_cycles_api.py",)),
    (35, "Phase 4 – Farm, Field and Crop Management", "Add geographic farm location support", "feat: capture farm geographic locations", ("frontend/src/pages/FarmsPage.tsx",)),
    (36, "Phase 4 – Farm, Field and Crop Management", "Implement crop database and crop varieties", "feat: add crop and variety management", ("backend/tests/api/test_crops_catalog_api.py", "backend/tests/api/test_crop_varieties_api.py")),
    (37, "Phase 4 – Farm, Field and Crop Management", "Add crop cultivation records", "feat: track crop cultivation records", ("backend/tests/unit/test_farms_models.py",)),
    (38, "Phase 4 – Farm, Field and Crop Management", "Implement crop growth stage tracking", "feat: track crop growth stages", ("backend/tests/unit/test_farms_serializers.py",)),
    (39, "Phase 4 – Farm, Field and Crop Management", "Add soil information management", "feat: manage farm soil records", ("backend/tests/api/test_soil_irrigation_api.py",)),
    (40, "Phase 4 – Farm, Field and Crop Management", "Implement irrigation history tracking", "feat: track irrigation activities", ("backend/tests/unit/test_soft_delete.py",)),

    # Phase 5 – Crop Disease Detection (PR 041–052)
    (41, "Phase 5 – Crop Disease Detection", "Create disease detection database models", "feat: add disease detection models", ("backend/apps/disease_detection/__init__.py", "backend/apps/disease_detection/apps.py", "backend/apps/disease_detection/models.py")),
    (42, "Phase 5 – Crop Disease Detection", "Implement crop image upload API", "feat: add crop image upload endpoint", ("backend/apps/disease_detection/serializers.py", "backend/apps/disease_detection/urls.py")),
    (43, "Phase 5 – Crop Disease Detection", "Add image validation and preprocessing", "feat: validate and preprocess crop images", ("backend/apps/common/validators.py", "backend/ml_pipeline/preprocessing/image_processor.py")),
    (44, "Phase 5 – Crop Disease Detection", "Integrate agricultural image datasets", "data: add documented plant disease dataset pipeline", ("backend/ml_pipeline/datasets/disease_taxonomy.py", "backend/ml_pipeline/datasets/generators.py")),
    (45, "Phase 5 – Crop Disease Detection", "Implement disease classification training pipeline", "ml: add plant disease classification training pipeline", ("backend/ml_pipeline/disease_model/trainer.py", "backend/ml_pipeline/train_all.py")),
    (46, "Phase 5 – Crop Disease Detection", "Add CNN-based disease classification model", "ml: implement CNN disease classifier", ("backend/ml_pipeline/__init__.py", "backend/ml_pipeline/registry.py")),
    (47, "Phase 5 – Crop Disease Detection", "Integrate transfer learning architecture", "ml: add transfer learning for disease classification", ("docs/ml_models.md",)),
    (48, "Phase 5 – Crop Disease Detection", "Implement model evaluation metrics", "ml: evaluate disease classification performance", ("backend/tests/ml/test_disease_trainer.py", "backend/tests/ml/test_feature_extraction.py")),
    (49, "Phase 5 – Crop Disease Detection", "Add disease inference service", "feat: integrate disease model inference service", ("backend/ml_pipeline/disease_model/inference.py", "backend/apps/disease_detection/views.py")),
    (50, "Phase 5 – Crop Disease Detection", "Implement confidence-based prediction handling", "feat: handle uncertain disease predictions", ("backend/tests/ml/test_disease_edge_cases.py", "backend/tests/ml/test_model_unavailable_fallback.py")),
    (51, "Phase 5 – Crop Disease Detection", "Add disease prediction history", "feat: store crop disease prediction history", ("backend/tests/api/test_disease_detection_api.py",)),
    (52, "Phase 5 – Crop Disease Detection", "Build disease detection frontend workflow", "feat: implement crop disease analysis interface", ("frontend/src/pages/DiseaseDetectionPage.tsx",)),

    # Phase 6 – Disease Knowledge and Recommendations (PR 053–062)
    (53, "Phase 6 – Disease Knowledge and Recommendations", "Create agricultural disease knowledge models", "feat: add disease knowledge base models", ("backend/apps/recommendations/__init__.py", "backend/apps/recommendations/apps.py", "backend/apps/recommendations/models.py")),
    (54, "Phase 6 – Disease Knowledge and Recommendations", "Add supported crop disease information", "data: populate supported crop disease information", ("backend/apps/common/management/commands/seed_cropguard.py",)),
    (55, "Phase 6 – Disease Knowledge and Recommendations", "Implement disease symptom management", "feat: manage disease symptoms and indicators", ("backend/apps/recommendations/serializers.py",)),
    (56, "Phase 6 – Disease Knowledge and Recommendations", "Add preventive measure management", "feat: manage disease preventive measures", ("backend/tests/unit/test_recommendations_safety.py",)),
    (57, "Phase 6 – Disease Knowledge and Recommendations", "Implement recommendation generation engine", "feat: build disease recommendation engine", ("backend/apps/recommendations/services.py",)),
    (58, "Phase 6 – Disease Knowledge and Recommendations", "Add crop-specific recommendation filtering", "feat: personalize recommendations by crop", ("backend/apps/recommendations/urls.py",)),
    (59, "Phase 6 – Disease Knowledge and Recommendations", "Integrate crop growth stage into recommendations", "feat: consider crop growth stages in recommendations", ("backend/tests/unit/test_recommendations_services.py",)),
    (60, "Phase 6 – Disease Knowledge and Recommendations", "Implement agricultural expert review workflow", "feat: add expert recommendation review workflow", ("backend/apps/recommendations/views.py",)),
    (61, "Phase 6 – Disease Knowledge and Recommendations", "Add recommendation approval and rejection", "feat: manage recommendation approval decisions", ("backend/tests/api/test_expert_review_and_recommendations_api.py", "backend/tests/api/test_recommendations_reject_api.py")),
    (62, "Phase 6 – Disease Knowledge and Recommendations", "Build preventive recommendation frontend", "feat: implement preventive recommendations interface", ("frontend/src/pages/RecommendationsPage.tsx",)),

    # Phase 7 – Weather Intelligence (PR 063–072)
    (63, "Phase 7 – Weather Intelligence", "Configure external weather API integration", "feat: integrate external weather provider", ("backend/apps/weather/__init__.py", "backend/apps/weather/apps.py", "backend/apps/weather/models.py")),
    (64, "Phase 7 – Weather Intelligence", "Implement current weather service", "feat: retrieve current weather conditions", ("backend/apps/weather/services.py",)),
    (65, "Phase 7 – Weather Intelligence", "Add weather forecast functionality", "feat: retrieve weather forecasts", ("backend/tests/unit/test_weather_forecast.py",)),
    (66, "Phase 7 – Weather Intelligence", "Implement weather data caching", "perf: cache weather API responses", ("backend/tests/unit/test_weather_service_fallback.py",)),
    (67, "Phase 7 – Weather Intelligence", "Add farm-specific weather retrieval", "feat: retrieve weather by farm location", ("backend/apps/weather/views.py", "backend/apps/weather/urls.py")),
    (68, "Phase 7 – Weather Intelligence", "Implement rainfall monitoring", "feat: monitor rainfall conditions", ("backend/tests/api/test_weather_history_api.py",)),
    (69, "Phase 7 – Weather Intelligence", "Add weather-based irrigation recommendations", "feat: recommend irrigation using weather data", ("backend/tests/unit/test_weather_advisories.py",)),
    (70, "Phase 7 – Weather Intelligence", "Implement weather-based spraying alerts", "feat: add weather-based spraying warnings", ("backend/tests/unit/test_weather_advisories_frost_rain.py",)),
    (71, "Phase 7 – Weather Intelligence", "Add extreme weather notifications", "feat: notify farmers about extreme weather", ("backend/tests/api/test_weather_api.py",)),
    (72, "Phase 7 – Weather Intelligence", "Build weather intelligence dashboard", "feat: implement agricultural weather dashboard", ("frontend/src/pages/WeatherPage.tsx",)),

    # Phase 8 – Crop Yield Prediction (PR 073–082)
    (73, "Phase 8 – Crop Yield Prediction", "Create yield prediction database models", "feat: add crop yield prediction models", ("backend/apps/yield_prediction/__init__.py", "backend/apps/yield_prediction/apps.py", "backend/apps/yield_prediction/models.py")),
    (74, "Phase 8 – Crop Yield Prediction", "Add agricultural yield dataset pipeline", "data: implement crop yield dataset ingestion", ("backend/tests/unit/test_yield_prediction_model.py",)),
    (75, "Phase 8 – Crop Yield Prediction", "Implement yield data preprocessing", "ml: preprocess agricultural yield datasets", ("backend/apps/yield_prediction/serializers.py",)),
    (76, "Phase 8 – Crop Yield Prediction", "Add crop yield feature engineering", "ml: engineer crop yield prediction features", ("backend/tests/unit/test_yield_serializers.py",)),
    (77, "Phase 8 – Crop Yield Prediction", "Implement regression model training", "ml: train crop yield regression models", ("backend/ml_pipeline/yield_model/trainer.py",)),
    (78, "Phase 8 – Crop Yield Prediction", "Add Random Forest yield prediction", "ml: implement Random Forest yield prediction", ("backend/ml_pipeline/yield_model/inference.py",)),
    (79, "Phase 8 – Crop Yield Prediction", "Implement yield model evaluation", "ml: evaluate yield prediction performance", ("backend/tests/ml/test_yield_pipeline.py",)),
    (80, "Phase 8 – Crop Yield Prediction", "Create yield prediction API", "feat: implement crop yield prediction endpoint", ("backend/apps/yield_prediction/views.py", "backend/apps/yield_prediction/urls.py")),
    (81, "Phase 8 – Crop Yield Prediction", "Add yield prediction history", "feat: store historical yield predictions", ("backend/tests/api/test_yield_prediction_api.py",)),
    (82, "Phase 8 – Crop Yield Prediction", "Build yield prediction frontend", "feat: implement yield prediction interface", ("frontend/src/pages/YieldPredictionPage.tsx",)),

    # Phase 9 – Dashboards and Analytics (PR 083–092)
    (83, "Phase 9 – Dashboards and Analytics", "Implement farmer dashboard APIs", "feat: add farmer dashboard analytics", ("backend/apps/analytics/__init__.py", "backend/apps/analytics/apps.py", "backend/apps/analytics/urls.py")),
    (84, "Phase 9 – Dashboards and Analytics", "Build farmer overview dashboard", "feat: implement farmer overview dashboard", ("frontend/src/pages/DashboardPage.tsx",)),
    (85, "Phase 9 – Dashboards and Analytics", "Add agricultural expert dashboard", "feat: implement agricultural expert dashboard", ("backend/apps/analytics/views.py",)),
    (86, "Phase 9 – Dashboards and Analytics", "Build administrator dashboard", "feat: implement administrator dashboard", ("backend/tests/api/test_dashboard_roles_api.py",)),
    (87, "Phase 9 – Dashboards and Analytics", "Add research analyst dashboard", "feat: implement research analyst dashboard", ("backend/tests/api/test_ml_models_api.py",)),
    (88, "Phase 9 – Dashboards and Analytics", "Implement crop distribution analytics", "feat: analyze crop distribution statistics", ("backend/tests/integration/test_auth_dashboard_workflow.py",)),
    (89, "Phase 9 – Dashboards and Analytics", "Add disease trend analytics", "feat: analyze plant disease trends", ("backend/tests/api/test_disease_model_status_api.py",)),
    (90, "Phase 9 – Dashboards and Analytics", "Implement yield comparison analytics", "feat: compare historical crop yields", ("backend/tests/integration/test_yield_report_workflow.py",)),
    (91, "Phase 9 – Dashboards and Analytics", "Add interactive charts and filters", "feat: add interactive analytics filters", ("frontend/src/pages/ReportsPage.tsx",)),
    (92, "Phase 9 – Dashboards and Analytics", "Implement dashboard data export", "feat: export dashboard analytics data", ("backend/tests/api/test_reports_api.py",)),

    # Phase 10 – Notifications and Reports (PR 093–102)
    (93, "Phase 10 – Notifications and Reports", "Create notification management models", "feat: add notification management models", ("backend/apps/notifications/__init__.py", "backend/apps/notifications/apps.py", "backend/apps/notifications/models.py")),
    (94, "Phase 10 – Notifications and Reports", "Implement in-app notification service", "feat: implement in-app notifications", ("backend/apps/notifications/services.py", "backend/apps/notifications/urls.py")),
    (95, "Phase 10 – Notifications and Reports", "Add notification read and unread status", "feat: manage notification read status", ("backend/apps/notifications/views.py", "backend/tests/api/test_notifications_mark_all_api.py")),
    (96, "Phase 10 – Notifications and Reports", "Implement email notification integration", "feat: send agricultural email notifications", ("backend/tests/unit/test_notifications_service.py",)),
    (97, "Phase 10 – Notifications and Reports", "Add farmer crop reminders", "feat: schedule crop management reminders", ("frontend/src/pages/NotificationsPage.tsx", "backend/tests/api/test_notifications_api.py")),
    (98, "Phase 10 – Notifications and Reports", "Create reporting database models", "feat: add agricultural reporting models", ("backend/apps/common/models.py",)),
    (99, "Phase 10 – Notifications and Reports", "Implement disease detection reports", "feat: generate disease detection reports", ("backend/tests/integration/test_disease_expert_workflow.py",)),
    (100, "Phase 10 – Notifications and Reports", "Add crop yield reporting", "feat: generate crop yield reports", ("backend/tests/integration/test_weather_farm_workflow.py",)),
    (101, "Phase 10 – Notifications and Reports", "Implement CSV report exports", "feat: export agricultural reports as CSV", ("frontend/src/__tests__/ReportsPage.test.tsx",)),
    (102, "Phase 10 – Notifications and Reports", "Add PDF report generation", "feat: generate downloadable PDF reports", ("frontend/src/__tests__/ReportsNoExport.test.tsx",)),

    # Phase 11 – Knowledge Center, Administration and Security (PR 103–112)
    (103, "Phase 11 – Knowledge Center, Administration and Security", "Create agricultural knowledge center", "feat: add agricultural knowledge center", ("backend/apps/knowledge/__init__.py", "backend/apps/knowledge/apps.py", "backend/apps/knowledge/models.py")),
    (104, "Phase 11 – Knowledge Center, Administration and Security", "Implement crop cultivation guides", "feat: publish crop cultivation guides", ("backend/apps/knowledge/views.py", "backend/apps/knowledge/urls.py")),
    (105, "Phase 11 – Knowledge Center, Administration and Security", "Add disease knowledge search", "feat: search agricultural disease information", ("backend/tests/api/test_disease_knowledge_api.py", "backend/tests/api/test_knowledge_api.py")),
    (106, "Phase 11 – Knowledge Center, Administration and Security", "Implement knowledge article administration", "feat: manage agricultural knowledge articles", ("frontend/src/pages/KnowledgeCenterPage.tsx", "backend/tests/api/test_faqs_api.py")),
    (107, "Phase 11 – Knowledge Center, Administration and Security", "Add comprehensive audit logging", "feat: implement application audit logging", ("backend/apps/audit/__init__.py", "backend/apps/audit/apps.py", "backend/apps/audit/models.py", "backend/apps/audit/services.py")),
    (108, "Phase 11 – Knowledge Center, Administration and Security", "Implement administrative activity monitoring", "feat: monitor administrative activities", ("backend/apps/audit/middleware.py", "backend/apps/audit/serializers.py", "backend/apps/audit/views.py", "backend/apps/audit/urls.py", "frontend/src/pages/AuditLogsPage.tsx")),
    (109, "Phase 11 – Knowledge Center, Administration and Security", "Add API rate limiting", "security: enforce API rate limits", ("backend/apps/common/throttling.py", "backend/apps/common/exceptions.py", "backend/apps/common/pagination.py")),
    (110, "Phase 11 – Knowledge Center, Administration and Security", "Implement secure image storage access", "security: protect uploaded agricultural images", ("backend/tests/security/test_invalid_uploads.py", "backend/tests/unit/test_image_validator.py")),
    (111, "Phase 11 – Knowledge Center, Administration and Security", "Add application security headers", "security: configure secure HTTP headers", ("backend/apps/common/health.py", "backend/tests/api/test_system_settings_api.py")),
    (112, "Phase 11 – Knowledge Center, Administration and Security", "Implement API documentation", "docs: publish OpenAPI API documentation", ("backend/tests/api/test_health_schema_api.py",)),

    # Phase 12 – Testing, Optimization and Production Readiness (PR 113–120)
    (113, "Phase 12 – Testing, Optimization and Production Readiness", "Expand backend unit test coverage", "test: expand backend unit test coverage", ("backend/pytest.ini", "backend/tests/conftest.py", "backend/tests/factories.py")),
    (114, "Phase 12 – Testing, Optimization and Production Readiness", "Add frontend component test coverage", "test: cover frontend application components", ("frontend/vitest.config.ts", "frontend/src/__tests__/setup.ts", "frontend/src/__tests__/DashboardPage.test.tsx", "frontend/src/__tests__/LoginPage.test.tsx")),
    (115, "Phase 12 – Testing, Optimization and Production Readiness", "Implement end-to-end agricultural workflows", "test: cover critical farmer workflows end to end", ("frontend/playwright.config.ts", "frontend/e2e/01-auth-login-register.spec.ts", "frontend/e2e/03-disease-detection-workflow.spec.ts", "frontend/e2e/06-yield-prediction.spec.ts")),
    (116, "Phase 12 – Testing, Optimization and Production Readiness", "Add application security regression tests", "test: add security regression coverage", ("backend/tests/security/test_auth_security.py", "backend/tests/security/test_idor_field_creation.py", "backend/tests/security/test_idor_crop_cycle_creation.py", "backend/tests/security/test_self_deactivation_blocked.py")),
    (117, "Phase 12 – Testing, Optimization and Production Readiness", "Optimize backend database queries", "perf: optimize agricultural data queries", ("backend/tests/integration/test_admin_rbac_audit_workflow.py",)),
    (118, "Phase 12 – Testing, Optimization and Production Readiness", "Improve frontend performance and accessibility", "perf: improve frontend performance and accessibility", ("frontend/src/index.css", "frontend/tailwind.config.js", "frontend/postcss.config.js", "frontend/src/context/ToastContext.tsx")),
    (119, "Phase 12 – Testing, Optimization and Production Readiness", "Complete production deployment configuration", "build: prepare CropGuard production deployment", ("docs/deployment.md",)),
    (120, "Phase 12 – Testing, Optimization and Production Readiness", "Finalize application documentation and release", "docs: finalize CropGuard release documentation", ("docs/testing.md",)),
]

PR_MANIFEST: list[PRSpec] = [
    PRSpec(
        number=num,
        phase=phase,
        title=title,
        commit_message=commit_msg,
        developer=1 if num % 2 == 1 else 2,
        paths=paths,
    )
    for num, phase, title, commit_msg, paths in RAW_PRS
]


def get_prs_for_developer(developer: int) -> list[PRSpec]:
    return [pr for pr in PR_MANIFEST if pr.developer == developer]
