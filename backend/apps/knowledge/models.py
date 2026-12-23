import uuid

from django.conf import settings
from django.db import models

from apps.common.models import SoftDeleteModel, TimeStampedModel


class KnowledgeArticle(SoftDeleteModel):
    """Agricultural guides, seasonal farming tips, and disease prevention articles."""

    CATEGORY_CHOICES = [
        ("cultivation_guide", "Crop Cultivation Guide"),
        ("disease_prevention", "Disease Prevention"),
        ("seasonal_info", "Seasonal Farming Info"),
        ("weather_guidance", "Weather-Related Guidance"),
        ("soil_nutrition", "Soil & Nutrition"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    category = models.CharField(max_length=32, choices=CATEGORY_CHOICES, db_index=True)
    crop_name = models.CharField(max_length=80, blank=True, default="", db_index=True)
    disease_name = models.CharField(max_length=120, blank=True, default="")
    region = models.CharField(max_length=120, blank=True, default="", db_index=True)
    season = models.CharField(max_length=60, blank=True, default="")
    summary = models.TextField()
    content = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]


class FAQItem(TimeStampedModel):
    """Frequently asked agricultural and platform questions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.CharField(max_length=255)
    answer = models.TextField()
    category = models.CharField(max_length=64, default="general", db_index=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "created_at"]
