import uuid

from django.conf import settings
from django.db import models

from apps.common.models import SoftDeleteModel, TimeStampedModel
from apps.farms.models import Crop, CropCycle, Field


class MLModelVersion(TimeStampedModel):
    """Tracks deployed and candidate ML model versions and their evaluation metrics."""

    MODEL_TYPE_CHOICES = [
        ("disease_classification", "Disease Classification"),
        ("yield_prediction", "Yield Prediction"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    version = models.CharField(max_length=40)
    model_type = models.CharField(max_length=32, choices=MODEL_TYPE_CHOICES, db_index=True)
    architecture = models.CharField(max_length=160)
    training_dataset = models.CharField(max_length=200)
    trained_at = models.DateTimeField()
    metrics = models.JSONField(default=dict)
    supported_classes = models.JSONField(default=list, blank=True)
    known_limitations = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        unique_together = [("name", "version")]
        ordering = ["-trained_at"]

    def __str__(self):
        return f"{self.name} v{self.version}"


class DiseaseCategory(TimeStampedModel):
    """Categorizes plant diseases (fungal, bacterial, viral, physiological, healthy)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=80, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        verbose_name_plural = "Disease categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class CropImage(SoftDeleteModel):
    """Stores uploaded crop photographs with metadata and owner isolation."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="crop_images"
    )
    field = models.ForeignKey(
        Field, on_delete=models.SET_NULL, null=True, blank=True, related_name="crop_images"
    )
    crop = models.ForeignKey(
        Crop, on_delete=models.SET_NULL, null=True, blank=True, related_name="crop_images"
    )
    crop_cycle = models.ForeignKey(
        CropCycle, on_delete=models.SET_NULL, null=True, blank=True, related_name="crop_images"
    )
    image = models.ImageField(upload_to="crop_images/%Y/%m/")
    original_filename = models.CharField(max_length=255)
    image_format = models.CharField(max_length=16, default="JPEG")
    width = models.PositiveIntegerField(default=0)
    height = models.PositiveIntegerField(default=0)
    file_size_bytes = models.PositiveIntegerField(default=0)
    plant_part = models.CharField(max_length=40, default="leaf")

    class Meta:
        ordering = ["-created_at"]


class DiseasePrediction(SoftDeleteModel):
    """Stores AI disease detection results, confidence, severity, and review state."""

    STATUS_CHOICES = [
        ("completed", "Completed"),
        ("uncertain", "Uncertain / Low Confidence"),
        ("unsupported_image", "Unsupported Image"),
        ("model_unavailable", "Model Unavailable"),
        ("failed", "Failed"),
    ]
    REVIEW_STATUS_CHOICES = [
        ("pending", "Pending Review"),
        ("validated", "Validated by Expert"),
        ("corrected", "Corrected by Expert"),
        ("not_required", "No Review Required"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="disease_predictions"
    )
    crop_image = models.OneToOneField(
        CropImage, on_delete=models.CASCADE, related_name="prediction"
    )
    model_version = models.ForeignKey(
        MLModelVersion, on_delete=models.SET_NULL, null=True, blank=True
    )
    crop_name = models.CharField(max_length=80, blank=True, default="")
    predicted_label = models.CharField(max_length=120, db_index=True)
    disease_name = models.CharField(max_length=120, db_index=True)
    is_healthy = models.BooleanField(default=False, db_index=True)
    is_uncertain = models.BooleanField(default=False, db_index=True)
    confidence_score = models.FloatField(default=0.0)
    severity = models.CharField(max_length=24, default="unknown")
    status = models.CharField(
        max_length=24, choices=STATUS_CHOICES, default="completed", db_index=True
    )
    review_status = models.CharField(
        max_length=24, choices=REVIEW_STATUS_CHOICES, default="pending", db_index=True
    )
    top_predictions = models.JSONField(default=list, blank=True)
    diagnostics = models.JSONField(default=dict, blank=True)
    model_metadata_snapshot = models.JSONField(default=dict, blank=True)
    disclaimer = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["disease_name", "status"]),
        ]

    def __str__(self):
        return f"{self.crop_name}: {self.disease_name} ({self.confidence_score:.2f})"


class ExpertReview(TimeStampedModel):
    """Agricultural expert validation or correction of an AI disease prediction."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    prediction = models.ForeignKey(
        DiseasePrediction, on_delete=models.CASCADE, related_name="expert_reviews"
    )
    expert = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="expert_reviews",
    )
    is_ai_correct = models.BooleanField(default=True)
    confirmed_disease_name = models.CharField(max_length=120)
    confirmed_severity = models.CharField(max_length=24, default="moderate")
    notes = models.TextField()

    class Meta:
        ordering = ["-created_at"]
