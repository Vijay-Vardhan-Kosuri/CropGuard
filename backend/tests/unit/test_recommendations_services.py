import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from apps.disease_detection.models import CropImage, DiseasePrediction
from apps.recommendations.services import generate_recommendation_for_prediction


@pytest.mark.unit
def test_recommendation_generated_for_uncertain_prediction(create_user_with_role, make_leaf_image_bytes):
    farmer = create_user_with_role("rec_u@test.local", "farmer")
    img = CropImage.objects.create(
        owner=farmer,
        image=SimpleUploadedFile("u.png", make_leaf_image_bytes(), content_type="image/png"),
        original_filename="u.png",
    )
    pred = DiseasePrediction.objects.create(
        user=farmer,
        crop_image=img,
        crop_name="Tomato",
        predicted_label="Unknown / Uncertain",
        disease_name="Uncertain Diagnosis",
        is_healthy=False,
        is_uncertain=True,
        confidence_score=0.35,
        status="uncertain",
    )
    rec = generate_recommendation_for_prediction(pred, farmer)
    assert rec is not None
    assert rec.approval_status == "pending_approval"
    assert "low" in rec.summary.lower()
