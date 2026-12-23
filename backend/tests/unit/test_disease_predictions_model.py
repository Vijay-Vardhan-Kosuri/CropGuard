import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from apps.disease_detection.models import CropImage, DiseasePrediction


@pytest.mark.unit
def test_disease_prediction_str_contains_crop_and_disease(create_user_with_role, make_leaf_image_bytes):
    u = create_user_with_role("dp@test.local", "farmer")
    img = CropImage.objects.create(
        owner=u,
        image=SimpleUploadedFile("d.png", make_leaf_image_bytes(), content_type="image/png"),
        original_filename="d.png",
    )
    pred = DiseasePrediction.objects.create(
        user=u, crop_image=img, crop_name="Rice", predicted_label="Rice___Blast", disease_name="Rice Blast", confidence_score=0.91
    )
    assert "Rice" in str(pred)
    assert "Rice Blast" in str(pred)
