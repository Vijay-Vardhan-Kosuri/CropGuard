from rest_framework import serializers

from .models import DiseaseKnowledgeBase, PreventiveRecommendation


class DiseaseKnowledgeBaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiseaseKnowledgeBase
        fields = [
            "id",
            "disease_name",
            "scientific_name",
            "affected_crops",
            "symptoms",
            "possible_causes",
            "favorable_conditions",
            "disease_progression",
            "preventive_measures",
            "cultural_practices",
            "biological_controls",
            "ipm_recommendations",
            "expert_treatment_guidance",
            "safety_precautions",
            "references",
            "is_expert_reviewed",
            "created_at",
        ]


class PreventiveRecommendationSerializer(serializers.ModelSerializer):
    approved_by_name = serializers.CharField(
        source="approved_by.full_name", read_only=True, default=""
    )
    knowledge_detail = DiseaseKnowledgeBaseSerializer(source="knowledge_entry", read_only=True)

    class Meta:
        model = PreventiveRecommendation
        fields = [
            "id",
            "user",
            "prediction",
            "knowledge_entry",
            "knowledge_detail",
            "crop_name",
            "disease_name",
            "growth_stage",
            "region",
            "weather_context",
            "summary",
            "preventive_actions",
            "cultural_practices",
            "biological_controls",
            "ipm_guidance",
            "safety_precautions",
            "source_type",
            "approval_status",
            "approved_by",
            "approved_by_name",
            "approval_notes",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "user",
            "source_type",
            "approval_status",
            "approved_by",
            "created_at",
        ]
