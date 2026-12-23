from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.notifications.services import create_notification
from apps.rbac.permissions import HasRBACPermission, IsOwnerOrPrivileged

from .models import DiseaseKnowledgeBase, PreventiveRecommendation
from .serializers import DiseaseKnowledgeBaseSerializer, PreventiveRecommendationSerializer


class DiseaseKnowledgeBaseViewSet(viewsets.ModelViewSet):
    queryset = DiseaseKnowledgeBase.objects.all()
    serializer_class = DiseaseKnowledgeBaseSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": ["recommendations.view", "knowledge.view"],
        "retrieve": ["recommendations.view", "knowledge.view"],
        "create": ["recommendations.publish", "knowledge.manage"],
        "update": ["recommendations.publish", "knowledge.manage"],
        "partial_update": ["recommendations.publish", "knowledge.manage"],
        "destroy": "knowledge.manage",
    }
    search_fields = ["disease_name", "scientific_name", "symptoms", "preventive_measures"]


class PreventiveRecommendationViewSet(viewsets.ModelViewSet):
    serializer_class = PreventiveRecommendationSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission, IsOwnerOrPrivileged]
    view_all_permission = "recommendations.publish"
    publish_permission = "recommendations.publish"
    required_permission_map = {
        "list": "recommendations.view",
        "retrieve": "recommendations.view",
        "create": "recommendations.publish",
        "update": "recommendations.publish",
        "partial_update": "recommendations.publish",
        "destroy": "recommendations.publish",
        "approve": "recommendations.publish",
        "reject": "recommendations.publish",
    }
    filterset_fields = ["crop_name", "disease_name", "source_type", "approval_status"]
    search_fields = ["crop_name", "disease_name", "summary"]

    def get_queryset(self):
        qs = PreventiveRecommendation.objects.select_related(
            "knowledge_entry", "approved_by", "user"
        )
        user = self.request.user
        if (
            user.is_superuser
            or user.has_role("super_admin")
            or user.has_perm_code("recommendations.publish")
            or user.has_perm_code("disease.view_all")
        ):
            return qs
        return qs.filter(user=user)

    def perform_create(self, serializer):
        obj = serializer.save(
            user=self.request.user,
            source_type="expert_verified",
            approval_status="approved",
            approved_by=self.request.user,
        )
        log_audit_event(
            actor=self.request.user,
            action="recommendation.published",
            resource_type="PreventiveRecommendation",
            resource_id=str(obj.id),
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        rec = self.get_object()
        rec.approval_status = "approved"
        rec.source_type = "expert_verified"
        rec.approved_by = request.user
        rec.approval_notes = request.data.get("approval_notes", rec.approval_notes)
        if request.data.get("summary"):
            rec.summary = request.data["summary"]
        rec.save()

        create_notification(
            user=rec.user,
            title=f"Recommendation Approved: {rec.disease_name}",
            message=f"An agricultural expert verified preventive guidance for your {rec.crop_name} crop.",
            category="expert_review",
            related_resource_id=str(rec.id),
        )
        log_audit_event(
            actor=request.user,
            action="recommendation.approved",
            resource_type="PreventiveRecommendation",
            resource_id=str(rec.id),
            request=request,
        )
        return Response(PreventiveRecommendationSerializer(rec).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        rec = self.get_object()
        rec.approval_status = "rejected"
        rec.approved_by = request.user
        rec.approval_notes = request.data.get("approval_notes", "Rejected by agricultural expert.")
        rec.save()
        log_audit_event(
            actor=request.user,
            action="recommendation.rejected",
            resource_type="PreventiveRecommendation",
            resource_id=str(rec.id),
            request=request,
        )
        return Response(PreventiveRecommendationSerializer(rec).data)
