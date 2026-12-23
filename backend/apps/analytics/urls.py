from django.urls import path

from .views import (
    DashboardView,
    DiseaseReportView,
    ReportExportView,
    ReportsOverviewView,
    YieldReportView,
)

urlpatterns = [
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("reports/", ReportsOverviewView.as_view(), name="reports-overview"),
    path("reports/disease/", DiseaseReportView.as_view(), name="reports-disease"),
    path("reports/yield/", YieldReportView.as_view(), name="reports-yield"),
    path("reports/export/", ReportExportView.as_view(), name="reports-export"),
]
