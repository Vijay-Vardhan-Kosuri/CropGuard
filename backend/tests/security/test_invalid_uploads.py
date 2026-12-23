import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.security
def test_reject_non_image_file_extension(auth_client_for):
    client, _ = auth_client_for("farmer")
    bad_file = SimpleUploadedFile("script.php", b"<?php echo 1; ?>", content_type="text/plain")
    res = client.post("/api/v1/disease-detection/analyze/", {"image": bad_file, "crop_name": "Tomato"}, format="multipart")
    assert res.status_code == 400


@pytest.mark.security
def test_reject_spoofed_png_with_text_payload(auth_client_for):
    client, _ = auth_client_for("farmer")
    fake_png = SimpleUploadedFile("fake.png", b"not-a-real-image-header", content_type="image/png")
    res = client.post("/api/v1/disease-detection/analyze/", {"image": fake_png, "crop_name": "Tomato"}, format="multipart")
    assert res.status_code == 400
