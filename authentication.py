"""Supabase Auth integration and GreenSwap profile lookup."""

from __future__ import annotations

import streamlit as st

from database import clear_auth_session, set_auth_session, supabase
from utils.validators import validate_registration


def register_user(name: str, email: str, password: str, phone: str = "") -> dict:
    """Create a Supabase Auth account; database.sql creates the matching profile."""
    details = validate_registration(name, email, password, phone)

    try:
        result = supabase.auth.sign_up(
            {
                "email": details["email"],
                "password": details["password"],
                "options": {
                    "data": {
                        "name": details["name"],
                        "phone": details["phone"],
                    }
                },
            }
        )
        if not getattr(result, "user", None):
            raise ValueError("Registration could not be completed. Please try again.")

        # Supabase returns no session when email confirmation is enabled.
        session = getattr(result, "session", None)
        if session:
            set_auth_session(session)
            profile_result = (
                supabase.table("users")
                .select("id,name,email,phone,role,status,created_at")
                .eq("auth_user_id", result.user.id)
                .limit(1)
                .execute()
            )
            profiles = profile_result.data or []
            if not profiles:
                clear_auth_session()
                raise ValueError(
                    "Your Auth account was created, but its GreenSwap profile was not found. "
                    "Run database.sql in Supabase, then try registering again with a new email."
                )
            st.session_state["user_id"] = profiles[0]["id"]

        return {
            "email": details["email"],
            "requires_email_confirmation": session is None,
        }

    except ValueError:
        raise
    except Exception as error:
        message = str(error).lower()
        if "already registered" in message or "already exists" in message:
            raise ValueError("An account with this email already exists.") from error
        raise ValueError(f"Registration failed: {error}") from error


def login_user(email: str, password: str) -> dict | None:
    """Authenticate with Supabase, then load the matching application profile."""
    clean_email = (email or "").strip().lower()
    clean_password = password or ""
    if not clean_email or not clean_password:
        return None

    try:
        result = supabase.auth.sign_in_with_password(
            {"email": clean_email, "password": clean_password}
        )
        if not getattr(result, "user", None) or not getattr(result, "session", None):
            return None

        set_auth_session(result.session)
        profile_result = (
            supabase.table("users")
            .select("id,name,email,phone,role,status,created_at")
            .eq("auth_user_id", result.user.id)
            .limit(1)
            .execute()
        )
        profiles = profile_result.data or []
        if not profiles:
            clear_auth_session()
            return None

        user = profiles[0]
        if user.get("status") != "active":
            clear_auth_session()
            return None

        st.session_state["user_id"] = user["id"]
        return user

    except RuntimeError as error:
        clear_auth_session()
        # Missing credentials are a deployment/configuration problem, not a
        # wrong-password response. Let the UI display the actionable message.
        if "Supabase is not configured" in str(error):
            raise
        return None
    except Exception:
        clear_auth_session()
        return None


def current_user() -> dict | None:
    """Validate the saved Auth session and reload the active profile."""
    user_id = st.session_state.get("user_id")
    if not user_id or not st.session_state.get("access_token"):
        return None

    try:
        auth_result = supabase.auth.get_user()
        auth_user = getattr(auth_result, "user", None)
        if not auth_user:
            clear_auth_session()
            return None

        profile_result = (
            supabase.table("users")
            .select("id,name,email,phone,role,status,created_at")
            .eq("id", user_id)
            .eq("auth_user_id", auth_user.id)
            .limit(1)
            .execute()
        )
        profiles = profile_result.data or []
        if not profiles or profiles[0].get("status") != "active":
            clear_auth_session()
            return None
        return profiles[0]

    except Exception:
        clear_auth_session()
        return None


def logout_user() -> None:
    clear_auth_session()
