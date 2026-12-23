from django.urls import path

from .views import PredictYieldView, YieldPredictionDetailView, YieldPredictionHistoryView

urlpatterns = [
    path("yield-prediction/predict/", PredictYieldView.as_view(), name="yield-predict"),
    path("yield-prediction/history/", YieldPredictionHistoryView.as_view(), name="yield-history"),
    path("yield-prediction/<uuid:pk>/", YieldPredictionDetailView.as_view(), name="yield-detail"),
]
