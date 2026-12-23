import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from apps.common.validators import validate_image_file


@pytest.mark.unit
def test_validate_image_file_accepts_valid_png(make_leaf_image_bytes):
    f = SimpleUploadedFile("leaf.png", make_leaf_image_bytes("PNG"), content_type="image/png")
    meta = validate_image_file(f)
    assert meta["format"] == "PNG"
    assert meta["width"] == 128


@pytest.mark.unit
def test_validate_image_file_rejects_empty():
    f = SimpleUploadedFile("empty.png", b"", content_type="image/png")
    with pytest.raises(ValidationError):
        validate_image_file(f)
