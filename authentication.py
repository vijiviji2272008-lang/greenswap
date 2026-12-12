import re
import streamlit as st

from database import (
    supabase,
    set_auth_session,
    clear_auth_session
)


def register_user(name, email, password, phone=""):

    name = (name or "").strip()
    email = (email or "").strip().lower()
    phone = (phone or "").strip()
    password = password or ""

    if len(name) < 2:
        raise ValueError("Enter your name.")

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter a valid email address.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    try:
        result = supabase.auth.sign_up({
            "email": email,
            "password": password,
            "options": {
                "data": {
                    "name": name,
                    "phone": phone
                }
            }
        })

        if not result.user:
            raise ValueError("Registration failed. Please try again.")

        # Email confirmation is enabled.
        # The database trigger links the profile after confirmation.
        return {
            "email": email,
            "requires_email_confirmation": True
        }

    except ValueError:
        raise

    except Exception as error:
        message = str(error).lower()

        if "already registered" in message or "already exists" in message:
            raise ValueError(
                "An account with this email already exists."
            )

        raise ValueError(
            "Registration failed. Please check your details and try again."
        )


def login_user(email, password):

    email = (email or "").strip().lower()
    password = password or ""

    if not email or not password:
        return None

    try:
        result = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        if not result.user or not result.session:
            return None

        set_auth_session(result.session)

        auth_user_id = result.user.id

        profile = (
            supabase.table("users")
            .select(
                "id,name,email,phone,role,status,created_at"
            )
            .eq("auth_user_id", auth_user_id)
            .limit(1)
            .execute()
        )

        if not profile.data:
            clear_auth_session()
            return None

        user = profile.data[0]

        if user["status"] != "active":
            clear_auth_session()
            return None

        st.session_state["user_id"] = user["id"]

        return user

    except Exception:
        clear_auth_session()
        return None


def current_user():

    user_id = st.session_state.get("user_id")

    if not user_id:
        return None

    try:
        auth_result = supabase.auth.get_user()

        if not auth_result.user:
            clear_auth_session()
            st.session_state.pop("user_id", None)
            return None

        result = (
            supabase.table("users")
            .select(
                "id,name,email,phone,role,status,created_at"
            )
            .eq("id", user_id)
            .eq("auth_user_id", auth_result.user.id)
            .limit(1)
            .execute()
        )

        if not result.data:
            return None

        user = result.data[0]

        if user["status"] != "active":
            logout_user()
            return None

        return user

    except Exception:
        return None


def logout_user():

    clear_auth_session()
    st.session_state.pop("user_id", None)
