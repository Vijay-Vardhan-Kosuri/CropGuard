from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CropCycleViewSet,
    CropVarietyViewSet,
    CropViewSet,
    FarmViewSet,
    FieldInspectionViewSet,
    FieldViewSet,
    IrrigationRecordViewSet,
    SoilRecordViewSet,
)

router = DefaultRouter()
router.register("farms", FarmViewSet, basename="farms")
router.register("fields", FieldViewSet, basename="fields")
router.register("crops", CropViewSet, basename="crops")
router.register("crop-varieties", CropVarietyViewSet, basename="crop-varieties")
router.register("crop-cycles", CropCycleViewSet, basename="crop-cycles")
router.register("soil-records", SoilRecordViewSet, basename="soil-records")
router.register("irrigation-records", IrrigationRecordViewSet, basename="irrigation-records")
router.register("field-inspections", FieldInspectionViewSet, basename="field-inspections")

urlpatterns = [
    path("", include(router.urls)),
]
