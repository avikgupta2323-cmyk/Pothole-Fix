import sys
import imghdr
import uuid
from pathlib import Path

from PIL import Image, ImageOps

# Get the directory of the current file and ensure parent is in path
CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Create uploads directory if it doesn't exist
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True, parents=True)
ALLOWED_TYPES = {"jpeg": ".jpg", "png": ".png", "webp": ".webp"}


def save_uploaded_image(uploaded_file, prefix="report") -> str | None:
    if not uploaded_file:
        return None
    payload = uploaded_file.getvalue()
    detected = imghdr.what(None, payload)
    if detected not in ALLOWED_TYPES:
        raise ValueError("Please upload a JPG, PNG, or WEBP image.")

    image = Image.open(uploaded_file)
    image = ImageOps.exif_transpose(image).convert("RGB")
    image.thumbnail((1600, 1600))

    filename = f"{prefix}_{uuid.uuid4().hex}{ALLOWED_TYPES[detected]}"
    path = UPLOAD_DIR / filename
    image.save(path, quality=88, optimize=True)
    return str(path)


def predict_severity_placeholder(image_path: str | None) -> str:
    return "AI placeholder: visual severity model not connected yet."

