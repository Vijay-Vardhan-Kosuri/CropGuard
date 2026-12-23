from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.notifications.services import create_notification
from apps.rbac.permissions import HasRBACPermission, IsOwnerOrPrivileged
from ml_pipeline.yield_model.inference import predict_yield

from .models import YieldPrediction
from .serializers import YieldPredictionInputSerializer, YieldPredictionSerializer


class PredictYieldView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = "yield.predict"

    def post(self, request):
        serializer = YieldPredictionInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        ml_payload = {
            "crop": data["crop_name"],
            "area_hectares": data["area_hectares"],
            "soil_type": data["soil_type"],
            "irrigation_method": data["irrigation_method"],
            "rainfall_mm": data["rainfall_mm"],
            "temperature_c": data["temperature_c"],
            "humidity_pct": data["humidity_pct"],
            "nitrogen_ppm": data.get("nitrogen_ppm", 80.0),
            "phosphorus_ppm": data.get("phosphorus_ppm", 40.0),
            "potassium_ppm": data.get("potassium_ppm", 60.0),
            "fertilizer_kg_ha": data.get("fertilizer_kg_ha", 120.0),
            "soil_ph": data.get("soil_ph", 6.5),
            "historical_yield_kg_ha": data.get("historical_yield_kg_ha", 3500.0),
        }
        result = predict_yield(ml_payload)
        if result.get("status") == "model_unavailable":
            return Response(
                {"error": {"code": "model_unavailable", "message": result.get("error")}},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        input_obj = serializer.save(user=request.user)
        low, high = result["uncertainty_range_kg_per_hectare"]
        prediction = YieldPrediction.objects.create(
            user=request.user,
            input_record=input_obj,
            crop_name=data["crop_name"],
            predicted_yield_kg_per_hectare=result["predicted_yield_kg_per_hectare"],
            expected_total_production_kg=result["expected_total_production_kg"],
            uncertainty_low_kg_ha=low,
            uncertainty_high_kg_ha=high,
            historical_comparison_pct=result["historical_comparison_pct"],
            influencing_factors=result["influencing_factors"],
            model_name=result["model_name"],
            model_version=result["model_version"],
            model_metrics=result["metrics"],
            disclaimer=result["disclaimer"],
        )

        create_notification(
            user=request.user,
            title=f"Yield Prediction Ready: {prediction.crop_name}",
            message=(
                f"Estimated yield: {prediction.predicted_yield_kg_per_hectare:.0f} kg/ha "
                f"(Total: {prediction.expected_total_production_kg:.0f} kg)."
            ),
            category="yield_alert",
            related_resource_id=str(prediction.id),
        )
        log_audit_event(
            actor=request.user,
            action="yield.predicted",
            resource_type="YieldPrediction",
            resource_id=str(prediction.id),
            details={
                "crop": prediction.crop_name,
                "yield_kg_ha": prediction.predicted_yield_kg_per_hectare,
            },
            request=request,
        )
        return Response(YieldPredictionSerializer(prediction).data, status=status.HTTP_201_CREATED)


class YieldPredictionHistoryView(generics.ListAPIView):
    serializer_class = YieldPredictionSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission]
    required_permission = ["yield.view_own", "yield.view_all"]
    filterset_fields = ["crop_name"]
    search_fields = ["crop_name"]

    def get_queryset(self):
        qs = YieldPrediction.objects.select_related("input_record", "user")
        user = self.request.user
        if (
            user.is_superuser
            or user.has_role("super_admin")
            or user.has_perm_code("yield.view_all")
        ):
            return qs
        return qs.filter(user=user)


class YieldPredictionDetailView(generics.RetrieveAPIView):
    serializer_class = YieldPredictionSerializer
    permission_classes = [permissions.IsAuthenticated, HasRBACPermission, IsOwnerOrPrivileged]
    required_permission = ["yield.view_own", "yield.view_all"]
    view_all_permission = "yield.view_all"
    queryset = YieldPrediction.objects.select_related("input_record", "user")
