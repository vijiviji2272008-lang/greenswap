"""Reusable helpers for images and small UI elements."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from uuid import uuid4

import streamlit as st
from PIL import Image, UnidentifiedImageError

from config import CATEGORIES, MAX_UPLOAD_SIZE_BYTES, UPLOAD_DIR

ALLOWED_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp",
}


def save_image(uploaded_file) -> str | None:
    """Validate and save an uploaded image using a generated file name."""
    if uploaded_file is None:
        return None

    data = uploaded_file.getvalue()
    if not data:
        raise ValueError("The uploaded image is empty.")
    if len(data) > MAX_UPLOAD_SIZE_BYTES:
        limit_mb = MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)
        raise ValueError(f"Image must be {limit_mb} MB or smaller.")

    try:
        with Image.open(BytesIO(data)) as image:
            image_format = image.format
            image.verify()
        if image_format not in ALLOWED_FORMATS:
            raise ValueError("Only JPG, PNG and WEBP images are supported.")

        # Reopen and re-encode to avoid preserving arbitrary embedded metadata.
        with Image.open(BytesIO(data)) as image:
            if image.width > 6000 or image.height > 6000:
                raise ValueError("Image dimensions must not exceed 6000 × 6000 pixels.")
            image.load()
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
            extension = ALLOWED_FORMATS[image_format]
            filename = f"{uuid4().hex}{extension}"
            destination = UPLOAD_DIR / filename
            image.save(destination, format=image_format)

    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise ValueError("Upload a valid JPG, PNG or WEBP image.") from error

    return (Path("assets") / "uploads" / filename).as_posix()


def render_header(title: str, subtitle: str = "") -> None:
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def image_display(path: str | None) -> None:
    """Display only files contained in this project's uploads directory."""
    if not path:
        st.caption("No image uploaded.")
        return

    try:
        project_root = UPLOAD_DIR.parent.parent.resolve()
        candidate = (project_root / path).resolve()
        uploads_root = UPLOAD_DIR.resolve()
        if uploads_root not in candidate.parents or not candidate.is_file():
            st.caption("Product image unavailable.")
            return
        st.image(str(candidate), use_container_width=True)
    except (OSError, RuntimeError, ValueError):
        st.caption("Product image unavailable.")
