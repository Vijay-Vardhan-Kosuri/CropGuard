# Role-Based Access Control (RBAC)

CropGuard enforces 8 hierarchical roles and 27 granular module permissions on both backend (`HasRBACPermission`, `IsOwnerOrPrivileged`) and frontend (`ProtectedRoute`, `hasPermission`):

1. **Super Admin** (`super_admin`) — Full platform, RBAC, ML deployment, and system settings authority.
2. **Admin** (`admin`) — User management, operational oversight, reports, and audit log viewing.
3. **Agricultural Expert** (`agricultural_expert`) — Reviews/corrects AI disease predictions, approves/rejects preventive recommendations, publishes knowledge articles.
4. **Farmer** (`farmer`) — Manages own farms/fields/crop cycles, uploads leaf images, runs yield predictions, views personal weather/reports.
5. **Field Officer** (`field_officer`) — Views assigned/all farms and submits field inspection reports.
6. **Research Analyst** (`research_analyst`) — Evaluates ML models, analyzes disease trends, exports research reports.
7. **Data Analyst** (`data_analyst`) — Accesses analytical dashboards and exports yield/disease reports.
8. **Read-Only Auditor** (`read_only_auditor`) — Read-only access to authorized records and audit trails; all write HTTP methods are blocked with `403 Forbidden`.
