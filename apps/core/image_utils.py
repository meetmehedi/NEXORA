"""Image resizing and optimization utilities."""

from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from PIL import Image, ImageOps


def optimize_image_field(field_file, max_size: tuple[int, int] = (1600, 1600), quality: int = 85) -> None:
    """Auto-orient and downscale oversized raster images before persisting."""
    if not field_file or not getattr(field_file, "name", ""):
        return
    # Skip if already persisted and unchanged in this request
    if getattr(field_file, "_committed", True):
        return

    ext = Path(field_file.name).suffix.lower()
    if ext == ".svg" or ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        return

    pos = field_file.tell() if hasattr(field_file, "tell") else 0
    try:
        img = Image.open(field_file)
        img = ImageOps.exif_transpose(img)
        if img.width > max_size[0] or img.height > max_size[1]:
            img.thumbnail(max_size, Image.Resampling.LANCZOS)

        output = BytesIO()
        if ext in {".jpg", ".jpeg"}:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            img.save(output, format="JPEG", quality=quality, optimize=True)
        elif ext == ".webp":
            img.save(output, format="WEBP", quality=quality, method=4)
        else:
            img.save(output, format="PNG", optimize=True)

        output.seek(0)
        field_file.save(Path(field_file.name).name, ContentFile(output.read()), save=False)
    except Exception:
        if hasattr(field_file, "seek"):
            field_file.seek(pos)
