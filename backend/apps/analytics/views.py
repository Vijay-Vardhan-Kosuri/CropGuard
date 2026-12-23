import csv
from io import BytesIO, StringIO

from django.db.models import Avg, Count, Sum
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.disease_detection.models import DiseasePrediction
from apps.farms.models import CropCycle, Farm, FieldInspection
from apps.notifications.models import Notification
from apps.rbac.permissions import HasRBACPermission
from apps.recommendations.models import PreventiveRecommendation
from apps.weather.services import fetch_current_weather
from apps.yield_prediction.models import YieldPrediction
from ml_pipeline.registry import get_registry_status


class DashboardView(APIView):
    """Role-specific agricultural dashboard powered by real database records."""

    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "analytics.view"

    def get(self, request):
        user = request.user
        roles = user.get_role_codes()
        primary_role = roles[0] if roles else ("super_admin" if user.is_superuser else "farmer")

        is_global = (
            user.is_superuser
            or user.has_role("super_admin")
            or user.has_role("admin")
            or user.has_role("agricultural_expert")
            or user.has_role("research_analyst")
            or user.has_role("data_analyst")
            or user.has_role("field_officer")
            or user.has_role("read_only_auditor")
        )

        farms_qs = Farm.objects.all() if is_global else Farm.objects.filter(owner=user)
        cycles_qs = (
            CropCycle.objects.all()
            if is_global
            else CropCycle.objects.filter(field__farm__owner=user)
        )
        disease_qs = (
            DiseasePrediction.objects.all()
            if is_global
            else DiseasePrediction.objects.filter(user=user)
        )
        yield_qs = (
            YieldPrediction.objects.all()
            if is_global
            else YieldPrediction.objects.filter(user=user)
        )
        rec_qs = (
            PreventiveRecommendation.objects.all()
            if is_global
            else PreventiveRecommendation.objects.filter(user=user)
        )

        total_area = float(farms_qs.aggregate(total=Sum("total_area"))["total"] or 0.0)
        disease_by_name = list(
            disease_qs.values("disease_name").annotate(count=Count("id")).order_by("-count")[:8]
        )
        crop_dist = list(
            cycles_qs.values("crop__name").annotate(count=Count("id")).order_by("-count")[:8]
        )

        weather_summary = fetch_current_weather(user.preferred_location or "Pune,IN")
        unread_notifications = Notification.objects.filter(user=user, is_read=False).count()

        payload = {
            "role": primary_role,
            "roles": roles,
            "scope": "global" if is_global else "personal",
            "summary": {
                "total_farms": farms_qs.count(),
                "total_cultivated_area": round(total_area, 2),
                "active_crops": cycles_qs.filter(status="active").count(),
                "total_disease_analyses": disease_qs.count(),
                "healthy_scans": disease_qs.filter(is_healthy=True).count(),
                "diseased_scans": disease_qs.filter(is_healthy=False, is_uncertain=False).count(),
                "uncertain_scans": disease_qs.filter(is_uncertain=True).count(),
                "pending_expert_reviews": disease_qs.filter(review_status="pending").count(),
                "pending_recommendation_approvals": rec_qs.filter(
                    approval_status="pending_approval"
                ).count(),
                "total_yield_predictions": yield_qs.count(),
                "avg_predicted_yield_kg_ha": round(
                    float(
                        yield_qs.aggregate(avg=Avg("predicted_yield_kg_per_hectare"))["avg"] or 0.0
                    ),
                    2,
                ),
                "unread_notifications": unread_notifications,
            },
            "charts": {
                "disease_distribution": disease_by_name,
                "crop_distribution": crop_dist,
            },
            "weather_summary": weather_summary,
            "recent_diseases": list(
                disease_qs.values(
                    "id",
                    "crop_name",
                    "disease_name",
                    "confidence_score",
                    "severity",
                    "review_status",
                    "created_at",
                )[:5]
            ),
            "recent_recommendations": list(
                rec_qs.values(
                    "id",
                    "crop_name",
                    "disease_name",
                    "source_type",
                    "approval_status",
                    "created_at",
                )[:5]
            ),
        }

        if user.is_superuser or user.has_role("super_admin") or user.has_role("admin"):
            payload["admin_metrics"] = {
                "total_users": User.objects.count(),
                "active_users": User.objects.filter(is_active=True).count(),
                "field_inspections": FieldInspection.objects.count(),
                "audit_events_count": AuditLog.objects.count(),
                "ml_models": get_registry_status(),
            }
        elif user.has_role("research_analyst"):
            payload["research_metrics"] = {
                "ml_models": get_registry_status(),
                "reviewed_cases": disease_qs.filter(
                    review_status__in=["validated", "corrected"]
                ).count(),
            }

        return Response(payload)


def _apply_common_filters(qs, request, crop_field="crop_name"):
    date_from = request.query_params.get("date_from")
    date_to = request.query_params.get("date_to")
    crop = request.query_params.get("crop")
    if date_from:
        qs = qs.filter(created_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(created_at__date__lte=date_to)
    if crop:
        qs = qs.filter(**{f"{crop_field}__iexact": crop})
    return qs


class DiseaseReportView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "reports.view"

    def get(self, request):
        user = request.user
        is_global = (
            user.is_superuser
            or user.has_role("super_admin")
            or user.has_perm_code("disease.view_all")
        )
        qs = (
            DiseasePrediction.objects.all()
            if is_global
            else DiseasePrediction.objects.filter(user=user)
        )
        qs = _apply_common_filters(qs, request)

        summary = list(
            qs.values("crop_name", "disease_name").annotate(
                count=Count("id"), avg_conf=Avg("confidence_score")
            )
        )
        rows = list(
            qs.values(
                "id",
                "crop_name",
                "disease_name",
                "confidence_score",
                "severity",
                "review_status",
                "created_at",
            )[:100]
        )
        return Response({"total_records": qs.count(), "summary": summary, "records": rows})


class YieldReportView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "reports.view"

    def get(self, request):
        user = request.user
        is_global = (
            user.is_superuser
            or user.has_role("super_admin")
            or user.has_perm_code("yield.view_all")
        )
        qs = (
            YieldPrediction.objects.all()
            if is_global
            else YieldPrediction.objects.filter(user=user)
        )
        qs = _apply_common_filters(qs, request)

        by_crop = list(
            qs.values("crop_name").annotate(
                count=Count("id"),
                avg_yield_kg_ha=Avg("predicted_yield_kg_per_hectare"),
                total_expected_kg=Sum("expected_total_production_kg"),
            )
        )
        rows = list(
            qs.values(
                "id",
                "crop_name",
                "predicted_yield_kg_per_hectare",
                "expected_total_production_kg",
                "historical_comparison_pct",
                "created_at",
            )[:100]
        )
        return Response({"total_records": qs.count(), "by_crop": by_crop, "records": rows})


class ReportsOverviewView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "reports.view"

    def get(self, request):
        user = request.user
        is_global = (
            user.is_superuser
            or user.has_role("super_admin")
            or user.has_perm_code("farms.view_all")
        )
        farms_qs = Farm.objects.all() if is_global else Farm.objects.filter(owner=user)
        disease_qs = (
            DiseasePrediction.objects.all()
            if is_global
            else DiseasePrediction.objects.filter(user=user)
        )
        yield_qs = (
            YieldPrediction.objects.all()
            if is_global
            else YieldPrediction.objects.filter(user=user)
        )

        return Response(
            {
                "available_reports": [
                    {
                        "id": "disease",
                        "name": "Disease Detection Report",
                        "count": disease_qs.count(),
                    },
                    {
                        "id": "yield",
                        "name": "Crop Yield Prediction Report",
                        "count": yield_qs.count(),
                    },
                    {
                        "id": "farm",
                        "name": "Farm & Crop Performance Report",
                        "count": farms_qs.count(),
                    },
                ],
                "regional_disease_stats": list(
                    disease_qs.values("disease_name")
                    .annotate(count=Count("id"))
                    .order_by("-count")[:10]
                ),
                "crop_yield_stats": list(
                    yield_qs.values("crop_name")
                    .annotate(avg_yield=Avg("predicted_yield_kg_per_hectare"), count=Count("id"))
                    .order_by("-avg_yield")
                ),
            }
        )


class ReportExportView(APIView):
    """Export authorized disease, yield, or farm reports as CSV or PDF."""

    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "reports.export"

    def get(self, request):
        report_type = request.query_params.get("type", "disease")
        export_format = request.query_params.get("export_format", "csv").lower()
        user = request.user

        headers = []
        rows = []

        if report_type == "yield":
            is_global = (
                user.is_superuser
                or user.has_role("super_admin")
                or user.has_perm_code("yield.view_all")
            )
            qs = (
                YieldPrediction.objects.all()
                if is_global
                else YieldPrediction.objects.filter(user=user)
            )
            qs = _apply_common_filters(qs, request)
            headers = [
                "ID",
                "Crop",
                "Predicted Yield (kg/ha)",
                "Expected Total (kg)",
                "Vs Historical (%)",
                "Created At",
            ]
            for item in qs[:500]:
                rows.append(
                    [
                        str(item.id),
                        item.crop_name,
                        f"{item.predicted_yield_kg_per_hectare:.2f}",
                        f"{item.expected_total_production_kg:.2f}",
                        f"{item.historical_comparison_pct:.2f}",
                        item.created_at.strftime("%Y-%m-%d %H:%M"),
                    ]
                )
        elif report_type == "farm":
            is_global = (
                user.is_superuser
                or user.has_role("super_admin")
                or user.has_perm_code("farms.view_all")
            )
            qs = Farm.objects.all() if is_global else Farm.objects.filter(owner=user)
            headers = [
                "ID",
                "Farm Name",
                "Location",
                "Region",
                "Total Area",
                "Unit",
                "Water Availability",
            ]
            for item in qs[:500]:
                rows.append(
                    [
                        str(item.id),
                        item.name,
                        item.location_name,
                        item.region,
                        str(item.total_area),
                        item.area_unit,
                        item.water_availability,
                    ]
                )
        else:
            is_global = (
                user.is_superuser
                or user.has_role("super_admin")
                or user.has_perm_code("disease.view_all")
            )
            qs = (
                DiseasePrediction.objects.all()
                if is_global
                else DiseasePrediction.objects.filter(user=user)
            )
            qs = _apply_common_filters(qs, request)
            headers = [
                "ID",
                "Crop",
                "Disease",
                "Confidence (%)",
                "Severity",
                "Review Status",
                "Created At",
            ]
            for item in qs[:500]:
                rows.append(
                    [
                        str(item.id),
                        item.crop_name,
                        item.disease_name,
                        f"{item.confidence_score * 100:.1f}",
                        item.severity,
                        item.review_status,
                        item.created_at.strftime("%Y-%m-%d %H:%M"),
                    ]
                )

        if export_format == "pdf":
            buffer = BytesIO()
            p = canvas.Canvas(buffer, pagesize=letter)
            p.setFont("Helvetica-Bold", 14)
            p.drawString(40, 760, f"CropGuard - {report_type.title()} Report")
            p.setFont("Helvetica-Bold", 9)
            y = 730
            p.drawString(40, y, " | ".join(headers[:5]))
            p.setFont("Helvetica", 8)
            y -= 18
            for row in rows[:35]:
                p.drawString(40, y, " | ".join(str(c)[:22] for c in row[:5]))
                y -= 15
                if y < 50:
                    p.showPage()
                    y = 750
            p.showPage()
            p.save()
            buffer.seek(0)
            resp = HttpResponse(buffer.getvalue(), content_type="application/pdf")
            resp["Content-Disposition"] = (
                f'attachment; filename="cropguard-{report_type}-report.pdf"'
            )
            return resp

        csv_buf = StringIO()
        writer = csv.writer(csv_buf)
        writer.writerow(headers)
        writer.writerows(rows)
        resp = HttpResponse(csv_buf.getvalue(), content_type="text/csv")
        resp["Content-Disposition"] = f'attachment; filename="cropguard-{report_type}-report.csv"'
        return resp
