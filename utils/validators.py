"""Pure validation helpers that can be tested without Streamlit or Supabase."""

import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_registration(name: str, email: str, password: str, phone: str = "") -> dict:
    clean_name = (name or "").strip()
    clean_email = (email or "").strip().lower()
    clean_phone = (phone or "").strip()
    clean_password = password or ""

    if len(clean_name) < 2 or len(clean_name) > 120:
        raise ValueError("Name must contain between 2 and 120 characters.")
    if not EMAIL_RE.fullmatch(clean_email):
        raise ValueError("Enter a valid email address.")
    if len(clean_password) < 8:
        raise ValueError("Password must contain at least 8 characters.")
    if len(clean_phone) > 30:
        raise ValueError("Phone number must be 30 characters or fewer.")

    return {
        "name": clean_name,
        "email": clean_email,
        "password": clean_password,
        "phone": clean_phone,
    }
