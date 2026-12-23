"""Centralized definitions for CropGuard's 8 roles and granular permissions."""

PERMISSIONS_CATALOG = [
    # Users & RBAC
    ("users.view", "View users", "accounts"),
    ("users.manage", "Create, update, activate/deactivate users", "accounts"),
    ("rbac.view", "View roles and permissions", "rbac"),
    ("rbac.manage", "Create/edit roles, permissions, and assignments", "rbac"),
    ("system.settings", "Configure platform settings", "audit"),
    # Farms & Crops
    ("farms.view_own", "View own farms and fields", "farms"),
    ("farms.manage_own", "Create/edit/delete own farms and crops", "farms"),
    ("farms.view_all", "View all farms and crop records", "farms"),
    ("farms.inspect", "Record field observations and inspections", "farms"),
    # Disease Detection
    ("disease.analyze", "Upload crop images and run disease detection", "disease_detection"),
    ("disease.view_own", "View own disease detection history", "disease_detection"),
    ("disease.view_all", "View all disease detection records", "disease_detection"),
    ("disease.review", "Review and validate AI disease predictions", "disease_detection"),
    ("ml.manage", "Manage ML model versions and deployments", "disease_detection"),
    ("ml.evaluate", "Evaluate ML model metrics and datasets", "disease_detection"),
    # Recommendations & Knowledge
    ("recommendations.view", "View preventive recommendations", "recommendations"),
    ("recommendations.publish", "Create and approve recommendations", "recommendations"),
    ("knowledge.view", "Browse agricultural knowledge center", "knowledge"),
    ("knowledge.manage", "Publish and edit knowledge base articles", "knowledge"),
    # Weather
    ("weather.view", "View weather reports and alerts", "weather"),
    # Yield Prediction
    ("yield.predict", "Run crop yield predictions", "yield_prediction"),
    ("yield.view_own", "View own yield predictions", "yield_prediction"),
    ("yield.view_all", "View all yield predictions", "yield_prediction"),
    # Analytics & Reports
    ("analytics.view", "Access analytical dashboards", "analytics"),
    ("reports.view", "View reports", "analytics"),
    ("reports.export", "Export CSV and PDF reports", "analytics"),
    # Audit
    ("audit.view", "View audit logs and compliance trails", "audit"),
]

ROLE_DEFINITIONS = {
    "super_admin": {
        "name": "Super Admin",
        "hierarchy_level": 100,
        "description": "Highest authority with unrestricted platform, RBAC, ML deployment, and system access.",
        "permissions": [p[0] for p in PERMISSIONS_CATALOG],
    },
    "admin": {
        "name": "Admin",
        "hierarchy_level": 80,
        "description": "Platform administrator managing users, experts, crop databases, and operational reports.",
        "permissions": [
            "users.view",
            "users.manage",
            "rbac.view",
            "farms.view_all",
            "disease.view_all",
            "recommendations.view",
            "recommendations.publish",
            "knowledge.view",
            "knowledge.manage",
            "weather.view",
            "yield.view_all",
            "analytics.view",
            "reports.view",
            "reports.export",
            "audit.view",
        ],
    },
    "agricultural_expert": {
        "name": "Agricultural Expert",
        "hierarchy_level": 60,
        "description": "Agronomist reviewing AI disease predictions, validating diagnoses, and approving recommendations.",
        "permissions": [
            "farms.view_all",
            "disease.analyze",
            "disease.view_all",
            "disease.review",
            "recommendations.view",
            "recommendations.publish",
            "knowledge.view",
            "knowledge.manage",
            "weather.view",
            "yield.view_all",
            "analytics.view",
            "reports.view",
        ],
    },
    "farmer": {
        "name": "Farmer",
        "hierarchy_level": 30,
        "description": "Primary grower managing farms/fields/crops, uploading leaf images, and viewing weather & yield predictions.",
        "permissions": [
            "farms.view_own",
            "farms.manage_own",
            "disease.analyze",
            "disease.view_own",
            "recommendations.view",
            "knowledge.view",
            "weather.view",
            "yield.predict",
            "yield.view_own",
            "analytics.view",
            "reports.view",
            "reports.export",
        ],
    },
    "field_officer": {
        "name": "Field Officer",
        "hierarchy_level": 45,
        "description": "Inspects assigned farms, records field observations, and submits agricultural inspection reports.",
        "permissions": [
            "farms.view_all",
            "farms.inspect",
            "disease.analyze",
            "disease.view_all",
            "recommendations.view",
            "knowledge.view",
            "weather.view",
            "yield.view_all",
            "analytics.view",
            "reports.view",
        ],
    },
    "research_analyst": {
        "name": "Research Analyst",
        "hierarchy_level": 50,
        "description": "Analyzes disease trends, evaluates ML model performance, and generates research reports.",
        "permissions": [
            "farms.view_all",
            "disease.view_all",
            "ml.evaluate",
            "recommendations.view",
            "knowledge.view",
            "weather.view",
            "yield.view_all",
            "analytics.view",
            "reports.view",
            "reports.export",
        ],
    },
    "data_analyst": {
        "name": "Data Analyst",
        "hierarchy_level": 40,
        "description": "Accesses analytical dashboards, analyzes crop yield trends, and exports permitted reports.",
        "permissions": [
            "farms.view_all",
            "disease.view_all",
            "recommendations.view",
            "knowledge.view",
            "weather.view",
            "yield.view_all",
            "analytics.view",
            "reports.view",
            "reports.export",
        ],
    },
    "read_only_auditor": {
        "name": "Read-Only Auditor",
        "hierarchy_level": 35,
        "description": "Read-only compliance auditor accessing audit trails, login history, and authorized records.",
        "permissions": [
            "users.view",
            "rbac.view",
            "farms.view_all",
            "disease.view_all",
            "recommendations.view",
            "knowledge.view",
            "weather.view",
            "yield.view_all",
            "analytics.view",
            "reports.view",
            "audit.view",
        ],
    },
}


def sync_rbac_definitions():
    """Idempotently seed/update all permissions and 8 system roles."""
    from .models import Permission, Role

    perm_map = {}
    for code, name, module in PERMISSIONS_CATALOG:
        perm, _ = Permission.objects.update_or_create(
            code=code, defaults={"name": name, "module": module}
        )
        perm_map[code] = perm

    for code, cfg in ROLE_DEFINITIONS.items():
        role, _ = Role.objects.update_or_create(
            code=code,
            defaults={
                "name": cfg["name"],
                "hierarchy_level": cfg["hierarchy_level"],
                "description": cfg["description"],
                "is_system_role": True,
                "is_active": True,
            },
        )
        role.permissions.set([perm_map[p] for p in cfg["permissions"] if p in perm_map])
