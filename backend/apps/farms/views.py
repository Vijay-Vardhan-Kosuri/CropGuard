from rest_framework import permissions, status, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasRBACPermission, IsOwnerOrPrivileged

from .models import (
    Crop,
    CropCycle,
    CropVariety,
    Farm,
    Field,
    FieldInspection,
    IrrigationRecord,
    SoilRecord,
)
from .serializers import (
    CropCycleSerializer,
    CropSerializer,
    CropVarietySerializer,
    FarmSerializer,
    FieldInspectionSerializer,
    FieldSerializer,
    IrrigationRecordSerializer,
    SoilRecordSerializer,
)


def _can_view_all_farms(user):
    return (
        user.is_superuser
        or user.has_role("super_admin")
        or user.has_perm_code("farms.view_all")
    )


class FarmViewSet(viewsets.ModelViewSet):
    serializer_class = FarmSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission, IsOwnerOrPrivileged]
    view_all_permission = "farms.view_all"
    required_permission_map = {
        "list": ["farms.view_own", "farms.view_all"],
        "retrieve": ["farms.view_own", "farms.view_all"],
        "create": "farms.manage_own",
        "update": "farms.manage_own",
        "partial_update": "farms.manage_own",
        "destroy": "farms.manage_own",
    }
    filterset_fields = ["region", "water_availability", "area_unit"]
    search_fields = ["name", "location_name", "region"]

    def get_queryset(self):
        qs = Farm.objects.select_related("owner").prefetch_related("fields")
        if _can_view_all_farms(self.request.user):
            return qs
        return qs.filter(owner=self.request.user)

    def perform_create(self, serializer):
        farm = serializer.save(owner=self.request.user)
        log_audit_event(
            actor=self.request.user,
            action="farm.created",
            resource_type="Farm",
            resource_id=str(farm.id),
            details={"name": farm.name},
            request=self.request,
        )

    def perform_destroy(self, instance):
        instance.soft_delete()
        log_audit_event(
            actor=self.request.user,
            action="farm.deleted",
            resource_type="Farm",
            resource_id=str(instance.id),
            details={"name": instance.name},
            request=self.request,
        )


class FieldViewSet(viewsets.ModelViewSet):
    serializer_class = FieldSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission, IsOwnerOrPrivileged]
    view_all_permission = "farms.view_all"
    required_permission_map = {
        "list": ["farms.view_own", "farms.view_all"],
        "retrieve": ["farms.view_own", "farms.view_all"],
        "create": "farms.manage_own",
        "update": "farms.manage_own",
        "partial_update": "farms.manage_own",
        "destroy": "farms.manage_own",
    }
    filterset_fields = ["farm", "soil_type", "irrigation_method"]
    search_fields = ["name", "farm__name"]

    def get_queryset(self):
        qs = Field.objects.select_related("farm", "farm__owner")
        if _can_view_all_farms(self.request.user):
            return qs
        return qs.filter(farm__owner=self.request.user)

    def perform_create(self, serializer):
        farm = serializer.validated_data["farm"]
        if farm.owner != self.request.user and not (
            self.request.user.is_superuser or self.request.user.has_role("super_admin")
        ):
            raise PermissionDenied("You can only add fields to your own farms.")
        serializer.save()

    def perform_destroy(self, instance):
        instance.soft_delete()


class CropViewSet(viewsets.ModelViewSet):
    queryset = Crop.objects.prefetch_related("varieties").all()
    serializer_class = CropSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": ["farms.view_own", "farms.view_all", "knowledge.view"],
        "retrieve": ["farms.view_own", "farms.view_all", "knowledge.view"],
        "create": "knowledge.manage",
        "update": "knowledge.manage",
        "partial_update": "knowledge.manage",
        "destroy": "knowledge.manage",
    }
    filterset_fields = ["category"]
    search_fields = ["name", "scientific_name"]


class CropVarietyViewSet(viewsets.ModelViewSet):
    queryset = CropVariety.objects.select_related("crop").all()
    serializer_class = CropVarietySerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": ["farms.view_own", "farms.view_all", "knowledge.view"],
        "retrieve": ["farms.view_own", "farms.view_all", "knowledge.view"],
        "create": "knowledge.manage",
        "update": "knowledge.manage",
        "partial_update": "knowledge.manage",
        "destroy": "knowledge.manage",
    }
    filterset_fields = ["crop"]


class CropCycleViewSet(viewsets.ModelViewSet):
    serializer_class = CropCycleSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission, IsOwnerOrPrivileged]
    view_all_permission = "farms.view_all"
    required_permission_map = {
        "list": ["farms.view_own", "farms.view_all"],
        "retrieve": ["farms.view_own", "farms.view_all"],
        "create": "farms.manage_own",
        "update": "farms.manage_own",
        "partial_update": "farms.manage_own",
        "destroy": "farms.manage_own",
    }
    filterset_fields = ["field", "crop", "status", "growth_stage"]
    search_fields = ["crop__name", "field__name", "field__farm__name"]

    def get_queryset(self):
        qs = CropCycle.objects.select_related("field", "field__farm", "crop", "variety")
        if _can_view_all_farms(self.request.user):
            return qs
        return qs.filter(field__farm__owner=self.request.user)

    def perform_create(self, serializer):
        field = serializer.validated_data["field"]
        if field.farm.owner != self.request.user and not (
            self.request.user.is_superuser or self.request.user.has_role("super_admin")
        ):
            raise PermissionDenied("You cannot create crop cycles on another user's field.")
        serializer.save()

    def perform_destroy(self, instance):
        instance.soft_delete()


class SoilRecordViewSet(viewsets.ModelViewSet):
    serializer_class = SoilRecordSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission, IsOwnerOrPrivileged]
    view_all_permission = "farms.view_all"
    required_permission_map = {
        "list": ["farms.view_own", "farms.view_all"],
        "retrieve": ["farms.view_own", "farms.view_all"],
        "create": "farms.manage_own",
        "update": "farms.manage_own",
        "partial_update": "farms.manage_own",
        "destroy": "farms.manage_own",
    }
    filterset_fields = ["field"]

    def get_queryset(self):
        qs = SoilRecord.objects.select_related("field", "field__farm")
        if _can_view_all_farms(self.request.user):
            return qs
        return qs.filter(field__farm__owner=self.request.user)


class IrrigationRecordViewSet(viewsets.ModelViewSet):
    serializer_class = IrrigationRecordSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission, IsOwnerOrPrivileged]
    view_all_permission = "farms.view_all"
    required_permission_map = {
        "list": ["farms.view_own", "farms.view_all"],
        "retrieve": ["farms.view_own", "farms.view_all"],
        "create": "farms.manage_own",
        "update": "farms.manage_own",
        "partial_update": "farms.manage_own",
        "destroy": "farms.manage_own",
    }
    filterset_fields = ["field", "method"]

    def get_queryset(self):
        qs = IrrigationRecord.objects.select_related("field", "field__farm")
        if _can_view_all_farms(self.request.user):
            return qs
        return qs.filter(field__farm__owner=self.request.user)


class FieldInspectionViewSet(viewsets.ModelViewSet):
    serializer_class = FieldInspectionSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission_map = {
        "list": ["farms.view_own", "farms.view_all", "farms.inspect"],
        "retrieve": ["farms.view_own", "farms.view_all", "farms.inspect"],
        "create": "farms.inspect",
        "update": "farms.inspect",
        "partial_update": "farms.inspect",
        "destroy": "farms.inspect",
    }
    filterset_fields = ["field", "crop_health_status"]

    def get_queryset(self):
        qs = FieldInspection.objects.select_related("field", "field__farm", "inspector")
        if _can_view_all_farms(self.request.user):
            return qs
        return qs.filter(field__farm__owner=self.request.user)

    def perform_create(self, serializer):
        obj = serializer.save(inspector=self.request.user)
        log_audit_event(
            actor=self.request.user,
            action="field.inspection_submitted",
            resource_type="FieldInspection",
            resource_id=str(obj.id),
            details={"field": obj.field.name, "status": obj.crop_health_status},
            request=self.request,
        )
