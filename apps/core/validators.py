"""File upload validators for NEXORA media fields."""

from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_PDF_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".svg"}
ALLOWED_RASTER_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def validate_image_file(file_obj) -> None:
    """Validate uploaded image extension, size, and integrity."""
    if not file_obj:
        return
    ext = Path(file_obj.name).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            f"Unsupported image format '{ext}'. Allowed: JPG, PNG, WebP, SVG."
        )
    if file_obj.size and file_obj.size > MAX_IMAGE_SIZE_BYTES:
        raise ValidationError("Image file size must not exceed 5 MB.")

    if ext in ALLOWED_RASTER_EXTENSIONS:
        pos = file_obj.tell() if hasattr(file_obj, "tell") else 0
        try:
            img = Image.open(file_obj)
            img.verify()
        except (UnidentifiedImageError, OSError, SyntaxError) as exc:
            raise ValidationError("Uploaded file is not a valid image.") from exc
        finally:
            if hasattr(file_obj, "seek"):
                file_obj.seek(pos)


def validate_pdf_file(file_obj) -> None:
    """Validate uploaded PDF extension, magic header, and size."""
    if not file_obj:
        return
    ext = Path(file_obj.name).suffix.lower()
    if ext != ".pdf":
        raise ValidationError("Only PDF (.pdf) files are allowed.")
    if file_obj.size and file_obj.size > MAX_PDF_SIZE_BYTES:
        raise ValidationError("PDF file size must not exceed 15 MB.")

    pos = file_obj.tell() if hasattr(file_obj, "tell") else 0
    try:
        header = file_obj.read(5)
        if header != b"%PDF-":
            raise ValidationError("Uploaded file does not have a valid PDF signature.")
    finally:
        if hasattr(file_obj, "seek"):
            file_obj.seek(pos)
