import uuid

from django.conf import settings
from django.db import models

from apps.common.models import SoftDeleteModel, TimeStampedModel
from apps.disease_detection.models import DiseasePrediction


class DiseaseKnowledgeBase(TimeStampedModel):
    """Structured agronomic knowledge base for plant diseases."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    disease_name = models.CharField(max_length=150, db_index=True)
    scientific_name = models.CharField(max_length=180, blank=True, default="")
    affected_crops = models.JSONField(default=list)
    symptoms = models.TextField()
    possible_causes = models.TextField()
    favorable_conditions = models.TextField()
    disease_progression = models.TextField(blank=True, default="")
    preventive_measures = models.TextField()
    cultural_practices = models.TextField()
    biological_controls = models.TextField()
    ipm_recommendations = models.TextField()
    expert_treatment_guidance = models.TextField(blank=True, default="")
    safety_precautions = models.TextField(
        default=(
            "Always consult a certified agronomist and follow local agricultural extension "
            "labels before applying any crop protection product. Wear protective gear."
        )
    )
    references = models.JSONField(default=list, blank=True)
    is_expert_reviewed = models.BooleanField(default=True)

    class Meta:
        ordering = ["disease_name"]
        unique_together = [("disease_name",)]

    def __str__(self):
        return self.disease_name


class PreventiveRecommendation(SoftDeleteModel):
    """Actionable preventive recommendation generated from AI screening or experts."""

    SOURCE_CHOICES = [
        ("ai_generated", "AI-Generated Suggestion"),
        ("expert_verified", "Expert-Verified Recommendation"),
    ]
    APPROVAL_CHOICES = [
        ("pending_approval", "Pending Expert Approval"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recommendations"
    )
    prediction = models.ForeignKey(
        DiseasePrediction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recommendations",
    )
    knowledge_entry = models.ForeignKey(
        DiseaseKnowledgeBase,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recommendations",
    )
    crop_name = models.CharField(max_length=80)
    disease_name = models.CharField(max_length=150)
    growth_stage = models.CharField(max_length=40, default="vegetative")
    region = models.CharField(max_length=120, blank=True, default="")
    weather_context = models.JSONField(default=dict, blank=True)

    summary = models.TextField()
    preventive_actions = models.JSONField(default=list)
    cultural_practices = models.TextField(blank=True, default="")
    biological_controls = models.TextField(blank=True, default="")
    ipm_guidance = models.TextField(blank=True, default="")
    safety_precautions = models.TextField()

    source_type = models.CharField(
        max_length=24, choices=SOURCE_CHOICES, default="ai_generated", db_index=True
    )
    approval_status = models.CharField(
        max_length=24, choices=APPROVAL_CHOICES, default="pending_approval", db_index=True
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_recommendations",
    )
    approval_notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.crop_name} - {self.disease_name} ({self.approval_status})"
