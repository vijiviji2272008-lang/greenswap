"""Application configuration and shared constants."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

APP_NAME = "GreenSwap"
APP_DESCRIPTION = "Sustainable Product Exchange and Food Sharing Platform"

UPLOAD_DIR = BASE_DIR / "assets" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

try:
    MAX_UPLOAD_SIZE_MB = max(1, int(os.getenv("MAX_UPLOAD_SIZE_MB", "5")))
except (TypeError, ValueError):
    MAX_UPLOAD_SIZE_MB = 5

MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024

ALLOWED_IMAGE_TYPES = ("jpg", "jpeg", "png", "webp")

CATEGORIES = (
    "Clothing",
    "Books",
    "Electronics",
    "Home & Kitchen",
    "Furniture",
    "Toys",
    "Other",
)

# Values are stored exactly as written in the PostgreSQL listings table.
LISTING_TYPES = ("Donation", "Exchange", "Sale")
ITEM_CONDITIONS = ("New", "Like new", "Good", "Fair")
LISTING_STATUSES = ("available", "reserved", "completed", "removed")
