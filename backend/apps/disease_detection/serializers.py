from rest_framework import serializers

from .models import CropImage, DiseaseCategory, DiseasePrediction, ExpertReview, MLModelVersion


class MLModelVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModelVersion
        fields = [
            "id",
            "name",
            "version",
            "model_type",
            "architecture",
            "training_dataset",
            "trained_at",
            "metrics",
            "supported_classes",
            "known_limitations",
            "is_active",
        ]


class DiseaseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DiseaseCategory
        fields = ["id", "name", "description"]


class CropImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = CropImage
        fields = [
            "id",
            "image",
            "original_filename",
            "image_format",
            "width",
            "height",
            "file_size_bytes",
            "plant_part",
            "field",
            "crop",
            "created_at",
        ]


class ExpertReviewSerializer(serializers.ModelSerializer):
    expert_name = serializers.CharField(source="expert.full_name", read_only=True, default="")

    class Meta:
        model = ExpertReview
        fields = [
            "id",
            "prediction",
            "expert",
            "expert_name",
            "is_ai_correct",
            "confirmed_disease_name",
            "confirmed_severity",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "prediction", "expert", "created_at"]


class DiseasePredictionSerializer(serializers.ModelSerializer):
    crop_image = CropImageSerializer(read_only=True)
    expert_reviews = ExpertReviewSerializer(many=True, read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = DiseasePrediction
        fields = [
            "id",
            "user",
            "user_email",
            "crop_image",
            "crop_name",
            "predicted_label",
            "disease_name",
            "is_healthy",
            "is_uncertain",
            "confidence_score",
            "severity",
            "status",
            "review_status",
            "top_predictions",
            "diagnostics",
            "model_metadata_snapshot",
            "disclaimer",
            "expert_reviews",
            "created_at",
        ]


class AnalyzeDiseaseSerializer(serializers.Serializer):
    image = serializers.ImageField()
    crop_name = serializers.CharField(required=False, allow_blank=True, default="")
    field_id = serializers.UUIDField(required=False, allow_null=True)
    plant_part = serializers.CharField(required=False, default="leaf")
