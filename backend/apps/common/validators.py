from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_image_file(uploaded_file) -> dict:
    """Validate uploaded image extension, size, and actual image binary content."""
    if uploaded_file is None:
        raise ValidationError("An image file is required.")

    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            f"Unsupported image extension '{ext}'. Allowed: JPG, JPEG, PNG, WebP."
        )

    max_bytes = getattr(settings, "MAX_UPLOAD_IMAGE_SIZE_MB", 10) * 1024 * 1024
    if uploaded_file.size > max_bytes:
        raise ValidationError(
            f"Image file exceeds maximum allowed size of {settings.MAX_UPLOAD_IMAGE_SIZE_MB} MB."
        )

    if uploaded_file.size == 0:
        raise ValidationError("Uploaded image file is empty.")

    pos = uploaded_file.tell() if hasattr(uploaded_file, "tell") else 0
    raw = uploaded_file.read()
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(pos)

    try:
        with Image.open(BytesIO(raw)) as img:
            img.verify()
        with Image.open(BytesIO(raw)) as img:
            fmt = (img.format or "").upper()
            width, height = img.size
            if fmt not in ALLOWED_IMAGE_FORMATS:
                raise ValidationError(f"Unsupported image format '{fmt}'.")
            if width < 32 or height < 32:
                raise ValidationError("Image dimensions must be at least 32x32 pixels.")
            return {"format": fmt, "width": width, "height": height, "size_bytes": len(raw)}
    except (UnidentifiedImageError, OSError) as exc:
        raise ValidationError("Uploaded file is not a valid image.") from exc
