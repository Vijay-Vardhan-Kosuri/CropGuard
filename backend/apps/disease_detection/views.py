from io import BytesIO

from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from rest_framework import generics, permissions, status, viewsets
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.common.throttling import MLInferenceRateThrottle
from apps.common.validators import validate_image_file
from apps.farms.models import Crop, Field
from apps.notifications.services import create_notification
from apps.rbac.permissions import HasRBACPermission, IsOwnerOrPrivileged
from apps.recommendations.services import generate_recommendation_for_prediction
from ml_pipeline.disease_model.inference import predict_disease
from ml_pipeline.registry import get_registry_status

from .models import CropImage, DiseasePrediction, MLModelVersion
from .serializers import (
    AnalyzeDiseaseSerializer,
    DiseasePredictionSerializer,
    ExpertReviewSerializer,
    MLModelVersionSerializer,
)


class AnalyzeDiseaseView(APIView):
    """Upload a crop photograph and run AI-based plant disease classification."""

    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "disease.analyze"
    parser_classes = [MultiPartParser, FormParser]
    throttle_classes = [MLInferenceRateThrottle]

    def post(self, request):
        serializer = AnalyzeDiseaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded = serializer.validated_data["image"]
        try:
            img_meta = validate_image_file(uploaded)
        except DjangoValidationError as exc:
            return Response(
                {"error": {"code": "invalid_image", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        crop_name = serializer.validated_data.get("crop_name", "").strip()
        field_id = serializer.validated_data.get("field_id")
        plant_part = serializer.validated_data.get("plant_part", "leaf")

        field_obj = None
        if field_id:
            field_obj = get_object_or_404(Field, id=field_id)
            if field_obj.farm.owner != request.user and not request.user.has_perm_code(
                "farms.view_all"
            ):
                return Response(
                    {
                        "error": {
                            "code": "forbidden",
                            "message": "Cannot link image to another user's field.",
                        }
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        crop_obj = Crop.objects.filter(name__iexact=crop_name).first() if crop_name else None

        pos = uploaded.tell() if hasattr(uploaded, "tell") else 0
        image_bytes = uploaded.read()
        if hasattr(uploaded, "seek"):
            uploaded.seek(pos)

        crop_image = CropImage.objects.create(
            owner=request.user,
            field=field_obj,
            crop=crop_obj,
            image=uploaded,
            original_filename=uploaded.name,
            image_format=img_meta["format"],
            width=img_meta["width"],
            height=img_meta["height"],
            file_size_bytes=img_meta["size_bytes"],
            plant_part=plant_part,
        )

        result = predict_disease(image_bytes, crop_name=crop_name or None)
        if result.get("status") == "model_unavailable":
            pred = DiseasePrediction.objects.create(
                user=request.user,
                crop_image=crop_image,
                crop_name=crop_name or "Unknown",
                predicted_label="Model Unavailable",
                disease_name="Model Unavailable",
                is_healthy=False,
                is_uncertain=True,
                confidence_score=0.0,
                severity="unknown",
                status="model_unavailable",
                review_status="not_required",
                disclaimer=result.get("error", ""),
            )
            return Response(
                {
                    "prediction": DiseasePredictionSerializer(pred).data,
                    "error": result.get("error"),
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        prediction = DiseasePrediction.objects.create(
            user=request.user,
            crop_image=crop_image,
            crop_name=result.get("crop", crop_name or "Unknown"),
            predicted_label=result.get("predicted_label", "Unknown"),
            disease_name=result.get("disease_name", "Unknown"),
            is_healthy=result.get("is_healthy", False),
            is_uncertain=result.get("is_uncertain", True),
            confidence_score=result.get("confidence", 0.0),
            severity=result.get("severity", "unknown"),
            status=result.get("status", "completed"),
            review_status="not_required" if result.get("is_healthy") else "pending",
            top_predictions=result.get("top_predictions", []),
            diagnostics=result.get("diagnostics", {}),
            model_metadata_snapshot={
                "model_name": result.get("model_name"),
                "model_version": result.get("model_version"),
            },
            disclaimer=result.get("disclaimer", ""),
        )

        recommendation = generate_recommendation_for_prediction(prediction, request.user)

        if not prediction.is_healthy and prediction.status == "completed":
            create_notification(
                user=request.user,
                title=f"Disease Alert: {prediction.disease_name} ({prediction.crop_name})",
                message=(
                    f"AI screening detected {prediction.disease_name} with "
                    f"{prediction.confidence_score * 100:.1f}% confidence. Review preventive guidance."
                ),
                category="disease_alert",
                related_resource_id=str(prediction.id),
            )

        log_audit_event(
            actor=request.user,
            action="disease.analyzed",
            resource_type="DiseasePrediction",
            resource_id=str(prediction.id),
            details={
                "crop": prediction.crop_name,
                "disease": prediction.disease_name,
                "confidence": prediction.confidence_score,
                "status": prediction.status,
            },
            request=request,
        )

        return Response(
            {
                "prediction": DiseasePredictionSerializer(prediction).data,
                "recommendation_id": str(recommendation.id) if recommendation else None,
            },
            status=status.HTTP_201_CREATED,
        )


class DiseasePredictionHistoryView(generics.ListAPIView):
    serializer_class = DiseasePredictionSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = ["disease.view_own", "disease.view_all"]
    filterset_fields = ["crop_name", "is_healthy", "is_uncertain", "status", "review_status"]
    search_fields = ["crop_name", "disease_name", "predicted_label"]

    def get_queryset(self):
        qs = DiseasePrediction.objects.select_related("crop_image", "user").prefetch_related(
            "expert_reviews"
        )
        user = self.request.user
        if (
            user.is_superuser
            or user.has_role("super_admin")
            or user.has_perm_code("disease.view_all")
        ):
            return qs
        return qs.filter(user=user)


class DiseasePredictionDetailView(generics.RetrieveAPIView):
    serializer_class = DiseasePredictionSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission, IsOwnerOrPrivileged]
    required_permission = ["disease.view_own", "disease.view_all"]
    view_all_permission = "disease.view_all"
    queryset = DiseasePrediction.objects.select_related("crop_image", "user").prefetch_related(
        "expert_reviews"
    )


class ExpertReviewCreateView(APIView):
    """Allows Agricultural Experts to validate or correct an AI disease prediction."""

    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "disease.review"

    def post(self, request, pk):
        prediction = get_object_or_404(DiseasePrediction, pk=pk)
        serializer = ExpertReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(prediction=prediction, expert=request.user)

        prediction.review_status = "validated" if review.is_ai_correct else "corrected"
        if not review.is_ai_correct:
            prediction.disease_name = review.confirmed_disease_name
            prediction.severity = review.confirmed_severity
        prediction.save(update_fields=["review_status", "disease_name", "severity"])

        create_notification(
            user=prediction.user,
            title="Expert Diagnosis Review Completed",
            message=f"Agronomist reviewed your {prediction.crop_name} scan: {review.confirmed_disease_name}.",
            category="expert_review",
            related_resource_id=str(prediction.id),
        )
        log_audit_event(
            actor=request.user,
            action="disease.expert_reviewed",
            resource_type="DiseasePrediction",
            resource_id=str(prediction.id),
            details={
                "is_ai_correct": review.is_ai_correct,
                "confirmed": review.confirmed_disease_name,
            },
            request=request,
        )
        return Response(ExpertReviewSerializer(review).data, status=status.HTTP_201_CREATED)


class DiseaseReportPDFView(APIView):
    """Generate downloadable PDF diagnosis report for a prediction."""

    permission_classes = [permissions.IsAuthenticated, HasRBACPermission, IsOwnerOrPrivileged]
    required_permission = ["disease.view_own", "disease.view_all"]
    view_all_permission = "disease.view_all"

    def get(self, request, pk):
        prediction = get_object_or_404(DiseasePrediction, pk=pk)
        self.check_object_permissions(request, prediction)

        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, 750, "CropGuard - Plant Disease Screening Report")
        p.setFont("Helvetica", 11)
        p.drawString(50, 720, f"Report ID: {prediction.id}")
        p.drawString(50, 700, f"Date: {prediction.created_at.strftime('%Y-%m-%d %H:%M UTC')}")
        p.drawString(50, 680, f"Crop: {prediction.crop_name}")
        p.drawString(50, 660, f"Diagnosis: {prediction.disease_name}")
        p.drawString(50, 640, f"Confidence: {prediction.confidence_score * 100:.1f}%")
        p.drawString(50, 620, f"Severity: {prediction.severity.title()}")
        p.drawString(50, 600, f"Review Status: {prediction.get_review_status_display()}")
        p.drawString(50, 570, "Disclaimer:")
        p.setFont("Helvetica-Oblique", 9)
        p.drawString(50, 555, prediction.disclaimer[:110])
        p.showPage()
        p.save()

        buffer.seek(0)
        response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
        response["Content-Disposition"] = (
            f'attachment; filename="cropguard-diagnosis-{prediction.id}.pdf"'
        )
        return response


class MLModelStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(get_registry_status())


class MLModelVersionViewSet(viewsets.ModelViewSet):
    queryset = MLModelVersion.objects.all()
    serializer_class = MLModelVersionSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": ["ml.evaluate", "ml.manage", "analytics.view"],
        "retrieve": ["ml.evaluate", "ml.manage", "analytics.view"],
        "create": "ml.manage",
        "update": "ml.manage",
        "partial_update": "ml.manage",
        "destroy": "ml.manage",
    }
