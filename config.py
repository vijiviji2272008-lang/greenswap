import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

APP_NAME = "GreenSwap"
APP_DESCRIPTION = "Sustainable Product Exchange and Food Sharing Platform"

UPLOAD_DIR = BASE_DIR / "assets" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_SIZE_MB = 5

ALLOWED_IMAGE_TYPES = [
    "jpg",
    "jpeg",
    "png",
    "webp"
]

CATEGORIES = [
    "Clothing",
    "Books",
    "Electronics",
    "Home & Kitchen",
    "Furniture",
    "Toys",
    "Other"
]

LISTING_TYPES = [
    "Sell",
    "Exchange",
    "Donate"
]
