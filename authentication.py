"""Supabase Auth integration and GreenSwap profile lookup."""

from __future__ import annotations

import streamlit as st

from database import clear_auth_session, set_auth_session, supabase
from utils.validators import validate_registration

def register_user(name: str, email: str, password: str, phone: str = "") -> dict:

    """Register a new GreenSwap user using Supabase Auth."""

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
            raise ValueError(
                "Registration could not be completed. Please try again."
            )

        session = getattr(result, "session", None)

        # Email confirmation is enabled.
        # Do not query the protected users table without a session.

        if session is None:

            return {
                "email": details["email"],
                "requires_email_confirmation": True,
            }

        # A session is available.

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
                "Authentication succeeded, but the GreenSwap profile "
                "was not created. Please contact the administrator."
            )

        st.session_state["user_id"] = profiles[0]["id"]

        return {
            "email": details["email"],
            "requires_email_confirmation": False,
        }

    except ValueError:
        raise

    except Exception as error:

        message = str(error).lower()

        if "already registered" in message or "already exists" in message:

            raise ValueError(
                "An account with this email already exists."
            ) from error

        raise ValueError(
            f"Registration failed: {error}"
        ) from error



def login_user(email: str, password: str) -> dict:
    """Authenticate a user and retrieve their GreenSwap profile."""

    clean_email = (email or "").strip().lower()
    clean_password = password or ""

    if not clean_email or not clean_password:
        raise ValueError("Enter both your email and password.")

    try:
        result = supabase.auth.sign_in_with_password({
            "email": clean_email,
            "password": clean_password,
        })

        if not result.user or not result.session:
            raise ValueError(
                "Supabase did not return a login session. "
                "Check whether your email is confirmed."
            )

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
            raise ValueError(
                "Your Supabase account exists, but your GreenSwap "
                "profile is missing. Check the database.sql setup."
            )

        user = profiles[0]

        if user.get("status") != "active":
            clear_auth_session()
            raise ValueError(
                "Your GreenSwap account is suspended. Contact the administrator."
            )

        st.session_state["user_id"] = user["id"]

        return user

    except ValueError:
        raise

    except Exception as error:
        error_message = str(error).lower()

        clear_auth_session()

        if "invalid login credentials" in error_message:
            raise ValueError(
                "Incorrect email or password. Check your credentials."
            ) from error

        if "email not confirmed" in error_message:
            raise ValueError(
                "Your email address is not confirmed. "
                "Check your inbox and confirm your Supabase account."
            ) from error

        if "supabase configuration is missing" in error_message:
            raise ValueError(str(error)) from error

        if "permission denied" in error_message or "row-level security" in error_message:
            raise ValueError(
                "Your account authenticated, but Supabase denied access "
                "to the user profile. Check the users table RLS policy."
            ) from error

        raise ValueError(
            f"Login service error: {str(error)[:300]}"
        ) from error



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
