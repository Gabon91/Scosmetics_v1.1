from base64 import b64decode
from binascii import Error as Base64Error
from io import BytesIO

from PIL import Image, ImageOps

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_ENCODED_IMAGE_LENGTH = ((MAX_IMAGE_BYTES + 2) // 3) * 4
MAX_IMAGE_PIXELS = 24_000_000


def normalize_image_upload(encoded: str) -> bytes:
    invalid_image = "יש לבחור תמונת JPG, PNG או WebP תקינה."
    try:
        data = b64decode(encoded, validate=True)
    except (Base64Error, ValueError) as exc:
        raise ValueError(invalid_image) from exc
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError("גודל התמונה המרבי הוא 5 MB.")

    try:
        with Image.open(BytesIO(data), formats=["JPEG", "PNG", "WEBP"]) as source:
            if source.width * source.height > MAX_IMAGE_PIXELS:
                raise ValueError("התמונה גדולה מדי. יש לבחור תמונה של עד 24 מגה־פיקסל.")
            if getattr(source, "is_animated", False):
                raise ValueError("יש לבחור תמונה ללא אנימציה.")
            with ImageOps.exif_transpose(source) as oriented:
                oriented.thumbnail((1600, 1600))
                with oriented.convert("RGBA") as image:
                    output = BytesIO()
                    image.save(output, format="WEBP", quality=85)
    except (Image.DecompressionBombError, OSError, SyntaxError) as exc:
        raise ValueError(invalid_image) from exc

    return output.getvalue()
