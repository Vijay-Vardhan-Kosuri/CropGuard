from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AnalyzeDiseaseView,
    DiseasePredictionDetailView,
    DiseasePredictionHistoryView,
    DiseaseReportPDFView,
    ExpertReviewCreateView,
    MLModelStatusView,
    MLModelVersionViewSet,
)

router = DefaultRouter()
router.register("ml-models", MLModelVersionViewSet, basename="ml-models")

urlpatterns = [
    path("disease-detection/analyze/", AnalyzeDiseaseView.as_view(), name="disease-analyze"),
    path(
        "disease-detection/history/", DiseasePredictionHistoryView.as_view(), name="disease-history"
    ),
    path(
        "disease-detection/model-status/", MLModelStatusView.as_view(), name="disease-model-status"
    ),
    path(
        "disease-detection/<uuid:pk>/", DiseasePredictionDetailView.as_view(), name="disease-detail"
    ),
    path(
        "disease-detection/<uuid:pk>/report/",
        DiseaseReportPDFView.as_view(),
        name="disease-report-pdf",
    ),
    path(
        "disease-detection/<uuid:pk>/expert-review/",
        ExpertReviewCreateView.as_view(),
        name="disease-expert-review",
    ),
    path("", include(router.urls)),
]
