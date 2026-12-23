import pytest
from apps.common.validators import validate_image_file
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.unit
def test_validate_image_file_rejects_tiny_dimensions():
    from io import BytesIO
    from PIL import Image

    buf = BytesIO()
    Image.new("RGB", (10, 10), color=(0, 128, 0)).save(buf, format="PNG")
    f = SimpleUploadedFile("tiny.png", buf.getvalue(), content_type="image/png")
    with pytest.raises(ValidationError):
        validate_image_file(f)
