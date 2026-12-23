import uuid

from django.conf import settings
from django.db import models

from apps.common.models import SoftDeleteModel, TimeStampedModel


class Farm(SoftDeleteModel):
    """Represents an agricultural farm owned by a user."""

    AREA_UNIT_CHOICES = [
        ("acres", "Acres"),
        ("hectares", "Hectares"),
        ("sq_meters", "Square Meters"),
    ]
    WATER_AVAILABILITY_CHOICES = [
        ("abundant", "Abundant"),
        ("moderate", "Moderate"),
        ("scarce", "Scarce"),
        ("seasonal", "Seasonal"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="farms"
    )
    name = models.CharField(max_length=160)
    location_name = models.CharField(max_length=200)
    region = models.CharField(max_length=120, db_index=True)
    country = models.CharField(max_length=100, default="India")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    total_area = models.DecimalField(max_digits=10, decimal_places=2)
    area_unit = models.CharField(max_length=20, choices=AREA_UNIT_CHOICES, default="hectares")
    water_availability = models.CharField(
        max_length=20, choices=WATER_AVAILABILITY_CHOICES, default="moderate"
    )
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["owner", "is_deleted"]),
            models.Index(fields=["region"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.location_name})"


class Field(SoftDeleteModel):
    """Represents a specific agricultural plot/field within a Farm."""

    SOIL_TYPE_CHOICES = [
        ("loam", "Loam"),
        ("clay", "Clay"),
        ("sandy", "Sandy"),
        ("silt", "Silt"),
        ("black_cotton", "Black Cotton"),
        ("alluvial", "Alluvial"),
        ("red", "Red Soil"),
        ("laterite", "Laterite"),
    ]
    IRRIGATION_CHOICES = [
        ("drip", "Drip Irrigation"),
        ("sprinkler", "Sprinkler"),
        ("flood", "Flood / Surface"),
        ("furrow", "Furrow"),
        ("rainfed", "Rainfed"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="fields")
    name = models.CharField(max_length=120)
    area = models.DecimalField(max_digits=10, decimal_places=2)
    area_unit = models.CharField(max_length=20, choices=Farm.AREA_UNIT_CHOICES, default="hectares")
    soil_type = models.CharField(max_length=32, choices=SOIL_TYPE_CHOICES, default="loam")
    irrigation_method = models.CharField(max_length=32, choices=IRRIGATION_CHOICES, default="drip")
    ph_level = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["name"]
        unique_together = [("farm", "name")]

    def __str__(self):
        return f"{self.farm.name} - {self.name}"


class Crop(TimeStampedModel):
    """Master catalog of supported agricultural crops."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True, db_index=True)
    scientific_name = models.CharField(max_length=150, blank=True, default="")
    category = models.CharField(max_length=80, default="Cereal")
    typical_duration_days = models.PositiveIntegerField(default=120)
    optimal_temp_min_c = models.FloatField(default=15.0)
    optimal_temp_max_c = models.FloatField(default=32.0)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class CropVariety(TimeStampedModel):
    """Specific cultivar / variety of a Crop."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="varieties")
    name = models.CharField(max_length=120)
    disease_resistance_notes = models.TextField(blank=True, default="")

    class Meta:
        unique_together = [("crop", "name")]
        ordering = ["crop__name", "name"]

    def __str__(self):
        return f"{self.crop.name} - {self.name}"


class CropCycle(SoftDeleteModel):
    """Tracks a cultivated crop cycle on a specific Field."""

    GROWTH_STAGE_CHOICES = [
        ("germination", "Germination"),
        ("vegetative", "Vegetative"),
        ("flowering", "Flowering"),
        ("fruiting", "Fruiting / Grain Filling"),
        ("maturation", "Maturation"),
        ("harvested", "Harvested"),
    ]
    STATUS_CHOICES = [
        ("planned", "Planned"),
        ("active", "Active"),
        ("harvested", "Harvested"),
        ("failed", "Failed"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    field = models.ForeignKey(Field, on_delete=models.CASCADE, related_name="crop_cycles")
    crop = models.ForeignKey(Crop, on_delete=models.PROTECT, related_name="crop_cycles")
    variety = models.ForeignKey(
        CropVariety, on_delete=models.SET_NULL, null=True, blank=True, related_name="crop_cycles"
    )
    sowing_date = models.DateField(db_index=True)
    expected_harvest_date = models.DateField()
    actual_harvest_date = models.DateField(null=True, blank=True)
    growth_stage = models.CharField(
        max_length=24, choices=GROWTH_STAGE_CHOICES, default="germination"
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="active", db_index=True
    )
    expected_yield_kg = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    actual_yield_kg = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-sowing_date"]

    def __str__(self):
        return f"{self.crop.name} on {self.field.name} ({self.status})"


class SoilRecord(TimeStampedModel):
    """Soil nutrient and moisture measurement for a Field."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    field = models.ForeignKey(Field, on_delete=models.CASCADE, related_name="soil_records")
    recorded_date = models.DateField(db_index=True)
    ph = models.DecimalField(max_digits=4, decimal_places=2)
    nitrogen_ppm = models.FloatField(default=0.0)
    phosphorus_ppm = models.FloatField(default=0.0)
    potassium_ppm = models.FloatField(default=0.0)
    organic_matter_pct = models.FloatField(default=0.0)
    moisture_pct = models.FloatField(default=0.0)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-recorded_date"]


class IrrigationRecord(TimeStampedModel):
    """Irrigation activity log for a Field."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    field = models.ForeignKey(Field, on_delete=models.CASCADE, related_name="irrigation_records")
    irrigation_date = models.DateField(db_index=True)
    method = models.CharField(max_length=32, choices=Field.IRRIGATION_CHOICES, default="drip")
    duration_minutes = models.PositiveIntegerField(default=30)
    water_volume_liters = models.FloatField(default=0.0)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-irrigation_date"]


class FieldInspection(TimeStampedModel):
    """Agricultural inspection report submitted by Field Officers or Experts."""

    HEALTH_CHOICES = [
        ("excellent", "Excellent"),
        ("good", "Good"),
        ("moderate_stress", "Moderate Stress"),
        ("diseased", "Diseased"),
        ("critical", "Critical"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    field = models.ForeignKey(Field, on_delete=models.CASCADE, related_name="inspections")
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="field_inspections",
    )
    inspection_date = models.DateField(db_index=True)
    crop_health_status = models.CharField(max_length=24, choices=HEALTH_CHOICES, default="good")
    observations = models.TextField()
    recommendations_note = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-inspection_date"]
