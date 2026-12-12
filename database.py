
"""GreenSwap Supabase database connection."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv(Path(__file__).resolve().parent / ".env")


def get_setting(name: str) -> str | None:
    """Read configuration from Streamlit Cloud secrets or local .env."""

    try:
        value = st.secrets.get(name)
    except Exception:
        value = None

    value = value or os.getenv(name)
    return str(value).strip() if value else None


def get_supabase() -> Client:
    """Create or return the current session's Supabase client."""

    cached = st.session_state.get("_supabase_client")
    if cached is not None:
        return cached

    url = get_setting("SUPABASE_URL")

    # Support all three common Supabase key names.
    key = (
        get_setting("SUPABASE_PUBLISHABLE_KEY")
        or get_setting("SUPABASE_KEY")
        or get_setting("SUPABASE_ANON_KEY")
    )

    if not url or not key:
        raise RuntimeError(
            "Supabase configuration is missing. "
            "Check SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY "
            "in Streamlit Cloud → App settings → Secrets."
        )

    client = create_client(url, key)

    access_token = st.session_state.get("access_token")
    refresh_token = st.session_state.get("refresh_token")

    if access_token and refresh_token:
        try:
            client.auth.set_session(access_token, refresh_token)
        except Exception:
            st.session_state.pop("access_token", None)
            st.session_state.pop("refresh_token", None)
            st.session_state.pop("user_id", None)

    st.session_state["_supabase_client"] = client
    return client


class SupabaseProxy:
    """Keep existing supabase.table() and supabase.auth() calls working."""

    def __getattr__(self, name: str) -> Any:
        return getattr(get_supabase(), name)


supabase = SupabaseProxy()


def set_auth_session(session: Any) -> None:
    """Save a successful Supabase authentication session."""

    if not session or not session.access_token or not session.refresh_token:
        raise ValueError("Supabase did not return a valid login session.")

    client = get_supabase()

    client.auth.set_session(
        session.access_token,
        session.refresh_token
    )

    st.session_state["access_token"] = session.access_token
    st.session_state["refresh_token"] = session.refresh_token
    st.session_state["_supabase_client"] = client


def clear_auth_session() -> None:
    """Clear the current user's authentication session."""

    client = st.session_state.get("_supabase_client")

    if client is not None:
        try:
            client.auth.sign_out()
        except Exception:
            pass

    for key in (
        "access_token",
        "refresh_token",
        "user_id",
        "_supabase_client",
    ):
        st.session_state.pop(key, None)


def initialize_database() -> bool:
    """Database tables are created using database.sql in Supabase."""
    return True
