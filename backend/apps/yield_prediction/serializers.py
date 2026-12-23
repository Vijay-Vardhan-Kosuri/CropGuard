from rest_framework import serializers

from ml_pipeline.datasets.disease_taxonomy import SUPPORTED_CROPS

from .models import YieldPrediction, YieldPredictionInput


class YieldPredictionInputSerializer(serializers.ModelSerializer):
    class Meta:
        model = YieldPredictionInput
        fields = [
            "id",
            "field",
            "crop_name",
            "area_hectares",
            "soil_type",
            "irrigation_method",
            "sowing_date",
            "location_name",
            "rainfall_mm",
            "temperature_c",
            "humidity_pct",
            "nitrogen_ppm",
            "phosphorus_ppm",
            "potassium_ppm",
            "fertilizer_kg_ha",
            "soil_ph",
            "historical_yield_kg_ha",
        ]

    def validate_crop_name(self, value):
        if value not in SUPPORTED_CROPS:
            raise serializers.ValidationError(
                f"Unsupported crop '{value}'. Supported: {', '.join(SUPPORTED_CROPS)}"
            )
        return value

    def validate_area_hectares(self, value):
        if value <= 0 or value > 100000:
            raise serializers.ValidationError("Area must be between 0 and 100,000 hectares.")
        return value

    def validate_humidity_pct(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("Humidity must be between 0 and 100%.")
        return value

    def validate_soil_ph(self, value):
        if value < 0 or value > 14:
            raise serializers.ValidationError("Soil pH must be between 0 and 14.")
        return value


class YieldPredictionSerializer(serializers.ModelSerializer):
    input_record = YieldPredictionInputSerializer(read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = YieldPrediction
        fields = [
            "id",
            "user",
            "user_email",
            "input_record",
            "crop_name",
            "predicted_yield_kg_per_hectare",
            "expected_total_production_kg",
            "uncertainty_low_kg_ha",
            "uncertainty_high_kg_ha",
            "historical_comparison_pct",
            "influencing_factors",
            "model_name",
            "model_version",
            "model_metrics",
            "disclaimer",
            "created_at",
        ]
