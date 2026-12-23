import uuid

from django.conf import settings
from django.db import models

from apps.common.models import SoftDeleteModel, TimeStampedModel
from apps.farms.models import Field


class YieldPredictionInput(TimeStampedModel):
    """Stores validated agronomic input parameters for a yield prediction request."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    field = models.ForeignKey(Field, on_delete=models.SET_NULL, null=True, blank=True)
    crop_name = models.CharField(max_length=80)
    area_hectares = models.FloatField()
    soil_type = models.CharField(max_length=40)
    irrigation_method = models.CharField(max_length=40)
    sowing_date = models.DateField(null=True, blank=True)
    location_name = models.CharField(max_length=180, blank=True, default="")
    rainfall_mm = models.FloatField()
    temperature_c = models.FloatField()
    humidity_pct = models.FloatField()
    nitrogen_ppm = models.FloatField(default=80.0)
    phosphorus_ppm = models.FloatField(default=40.0)
    potassium_ppm = models.FloatField(default=60.0)
    fertilizer_kg_ha = models.FloatField(default=120.0)
    soil_ph = models.FloatField(default=6.5)
    historical_yield_kg_ha = models.FloatField(default=3500.0)


class YieldPrediction(SoftDeleteModel):
    """Stores regression output, uncertainty bounds, influencing factors, and model metadata."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="yield_predictions"
    )
    input_record = models.OneToOneField(
        YieldPredictionInput, on_delete=models.CASCADE, related_name="prediction"
    )
    crop_name = models.CharField(max_length=80, db_index=True)
    predicted_yield_kg_per_hectare = models.FloatField()
    expected_total_production_kg = models.FloatField()
    uncertainty_low_kg_ha = models.FloatField()
    uncertainty_high_kg_ha = models.FloatField()
    historical_comparison_pct = models.FloatField(default=0.0)
    influencing_factors = models.JSONField(default=list, blank=True)
    model_name = models.CharField(max_length=120)
    model_version = models.CharField(max_length=40)
    model_metrics = models.JSONField(default=dict, blank=True)
    disclaimer = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
