from .models import DiseaseKnowledgeBase, PreventiveRecommendation

DEFAULT_SAFETY_NOTE = (
    "Safety Precaution: CropGuard never prescribes unverified chemical dosages. "
    "Prioritize cultural and biological IPM controls first. If chemical intervention is "
    "considered, consult a licensed local agronomist and strictly follow product label PPE "
    "and pre-harvest interval instructions."
)


def generate_recommendation_for_prediction(prediction, user):
    """Create a contextual PreventiveRecommendation linked to the DiseaseKnowledgeBase."""
    if prediction.status in ("unsupported_image", "model_unavailable"):
        return None

    kb = DiseaseKnowledgeBase.objects.filter(disease_name__iexact=prediction.disease_name).first()
    region = getattr(user, "region", "") or ""
    if prediction.crop_image and prediction.crop_image.field:
        region = prediction.crop_image.field.farm.region or region

    if prediction.is_healthy:
        summary = (
            f"Your {prediction.crop_name} sample appears healthy ({prediction.confidence_score * 100:.1f}% confidence). "
            "Continue routine field scouting, balanced irrigation, and preventive sanitation."
        )
        actions = [
            "Maintain consistent soil moisture without waterlogging.",
            "Inspect lower leaves weekly for early spotting or pest activity.",
            "Keep field borders weed-free to reduce pathogen reservoirs.",
        ]
        cultural = "Rotate crops seasonally and sanitize pruning tools between plots."
        biological = "Preserve beneficial predators and apply compost tea or Trichoderma preventively if appropriate."
        ipm = "Continue yellow sticky traps and weekly visual scouting."
        source_type = "ai_generated"
        approval_status = "approved"
    elif prediction.is_uncertain:
        summary = (
            f"AI screening confidence is low ({prediction.confidence_score * 100:.1f}%). "
            "Submit a clearer close-up photograph in natural daylight and request an Agricultural Expert review."
        )
        actions = [
            "Retake photo of affected leaf against a plain background in diffused daylight.",
            "Isolate severely symptomatic plants until an agronomist confirms diagnosis.",
            "Avoid blind fungicide or bactericide spraying before confirmation.",
        ]
        cultural = "Avoid overhead irrigation until leaf symptoms are evaluated."
        biological = "Hold biological/chemical applications until confirmed."
        ipm = "Escalate case to an Agricultural Expert for visual verification."
        source_type = "ai_generated"
        approval_status = "pending_approval"
    else:
        summary = (
            f"AI screening indicates potential {prediction.disease_name} on {prediction.crop_name} "
            f"(confidence {prediction.confidence_score * 100:.1f}%, severity: {prediction.severity}). "
            "Recommended actions below are AI-generated from the Disease Knowledge Base and queued for expert review."
        )
        if kb:
            actions = [s.strip() for s in kb.preventive_measures.split(".") if s.strip()][:5]
            cultural = kb.cultural_practices
            biological = kb.biological_controls
            ipm = kb.ipm_recommendations
        else:
            actions = [
                "Remove and safely destroy heavily infected leaves away from the field.",
                "Switch from overhead to root-zone irrigation to reduce leaf wetness.",
                "Improve plant spacing and air circulation.",
            ]
            cultural = "Practice crop rotation and remove post-harvest crop residue."
            biological = "Consider Trichoderma or Bacillus subtilis bio-fungicides per local extension guidance."
            ipm = "Combine resistant varieties, sanitation, and threshold-based monitoring."
        source_type = "ai_generated"
        approval_status = "pending_approval"

    return PreventiveRecommendation.objects.create(
        user=user,
        prediction=prediction,
        knowledge_entry=kb,
        crop_name=prediction.crop_name or "Unknown",
        disease_name=prediction.disease_name,
        region=region,
        summary=summary,
        preventive_actions=actions,
        cultural_practices=cultural,
        biological_controls=biological,
        ipm_guidance=ipm,
        safety_precautions=kb.safety_precautions if kb else DEFAULT_SAFETY_NOTE,
        source_type=source_type,
        approval_status=approval_status,
    )
