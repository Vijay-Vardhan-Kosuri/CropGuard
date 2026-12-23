from rest_framework import serializers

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


class CropVarietySerializer(serializers.ModelSerializer):
    class Meta:
        model = CropVariety
        fields = ["id", "crop", "name", "disease_resistance_notes"]


class CropSerializer(serializers.ModelSerializer):
    varieties = CropVarietySerializer(many=True, read_only=True)

    class Meta:
        model = Crop
        fields = [
            "id",
            "name",
            "scientific_name",
            "category",
            "typical_duration_days",
            "optimal_temp_min_c",
            "optimal_temp_max_c",
            "description",
            "varieties",
        ]


class SoilRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = SoilRecord
        fields = [
            "id",
            "field",
            "recorded_date",
            "ph",
            "nitrogen_ppm",
            "phosphorus_ppm",
            "potassium_ppm",
            "organic_matter_pct",
            "moisture_pct",
            "notes",
            "created_at",
        ]

    def validate_ph(self, value):
        if value < 0 or value > 14:
            raise serializers.ValidationError("Soil pH must be between 0 and 14.")
        return value


class IrrigationRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = IrrigationRecord
        fields = [
            "id",
            "field",
            "irrigation_date",
            "method",
            "duration_minutes",
            "water_volume_liters",
            "notes",
            "created_at",
        ]


class CropCycleSerializer(serializers.ModelSerializer):
    crop_name = serializers.CharField(source="crop.name", read_only=True)
    variety_name = serializers.CharField(source="variety.name", read_only=True, default="")
    field_name = serializers.CharField(source="field.name", read_only=True)
    farm_name = serializers.CharField(source="field.farm.name", read_only=True)

    class Meta:
        model = CropCycle
        fields = [
            "id",
            "field",
            "field_name",
            "farm_name",
            "crop",
            "crop_name",
            "variety",
            "variety_name",
            "sowing_date",
            "expected_harvest_date",
            "actual_harvest_date",
            "growth_stage",
            "status",
            "expected_yield_kg",
            "actual_yield_kg",
            "notes",
            "created_at",
        ]

    def validate(self, attrs):
        sowing = attrs.get("sowing_date") or (self.instance.sowing_date if self.instance else None)
        expected = attrs.get("expected_harvest_date") or (
            self.instance.expected_harvest_date if self.instance else None
        )
        if sowing and expected and expected < sowing:
            raise serializers.ValidationError(
                {
                    "expected_harvest_date": "Expected harvest date cannot be earlier than sowing date."
                }
            )
        return attrs


class FieldSerializer(serializers.ModelSerializer):
    farm_name = serializers.CharField(source="farm.name", read_only=True)
    crop_cycles_count = serializers.IntegerField(source="crop_cycles.count", read_only=True)

    class Meta:
        model = Field
        fields = [
            "id",
            "farm",
            "farm_name",
            "name",
            "area",
            "area_unit",
            "soil_type",
            "irrigation_method",
            "ph_level",
            "notes",
            "crop_cycles_count",
            "created_at",
        ]

    def validate_area(self, value):
        if value <= 0:
            raise serializers.ValidationError("Field area must be positive.")
        return value


class FarmSerializer(serializers.ModelSerializer):
    owner_email = serializers.CharField(source="owner.email", read_only=True)
    owner_name = serializers.CharField(source="owner.full_name", read_only=True)
    fields = FieldSerializer(many=True, read_only=True)
    fields_count = serializers.IntegerField(source="fields.count", read_only=True)

    class Meta:
        model = Farm
        fields = [
            "id",
            "owner",
            "owner_email",
            "owner_name",
            "name",
            "location_name",
            "region",
            "country",
            "latitude",
            "longitude",
            "total_area",
            "area_unit",
            "water_availability",
            "description",
            "fields",
            "fields_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]

    def validate_total_area(self, value):
        if value <= 0:
            raise serializers.ValidationError("Total area must be greater than zero.")
        return value


class FieldInspectionSerializer(serializers.ModelSerializer):
    inspector_name = serializers.CharField(source="inspector.full_name", read_only=True, default="")
    field_name = serializers.CharField(source="field.name", read_only=True)
    farm_name = serializers.CharField(source="field.farm.name", read_only=True)

    class Meta:
        model = FieldInspection
        fields = [
            "id",
            "field",
            "field_name",
            "farm_name",
            "inspector",
            "inspector_name",
            "inspection_date",
            "crop_health_status",
            "observations",
            "recommendations_note",
            "created_at",
        ]
        read_only_fields = ["id", "inspector", "created_at"]
