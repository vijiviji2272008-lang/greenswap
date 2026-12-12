"""Session-scoped Supabase client helpers for Streamlit."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from supabase import Client, create_client

# Load the project .env file for local runs. Streamlit Cloud uses st.secrets.
load_dotenv(Path(__file__).resolve().parent / ".env", override=False)


def _setting(name: str) -> str | None:
    """Read a setting from Streamlit secrets first, then the local environment."""
    value: Any = None
    try:
        value = st.secrets.get(name)
    except Exception:
        # A local .env file is sufficient when running outside Streamlit Cloud.
        value = None
    value = value or os.getenv(name)
    return str(value).strip() if value else None


def get_supabase() -> Client:
    """Return a Supabase client belonging only to the current Streamlit session."""
    cached = st.session_state.get("_supabase_client")
    if cached is not None:
        return cached

    url = _setting("SUPABASE_URL")
    key = (
        _setting("SUPABASE_PUBLISHABLE_KEY")
        or _setting("SUPABASE_KEY")
        or _setting("SUPABASE_ANON_KEY")
    )
    if not url or not key:
        raise RuntimeError(
            "Supabase is not configured. Add SUPABASE_URL and one key named "
            "SUPABASE_PUBLISHABLE_KEY, SUPABASE_KEY, or SUPABASE_ANON_KEY "
            "to your .env file or Streamlit app secrets."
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
    """Resolve Supabase on each access, preserving the existing table/rpc syntax."""

    def __getattr__(self, name: str) -> Any:
        return getattr(get_supabase(), name)


supabase = SupabaseProxy()


def set_auth_session(session: Any) -> None:
    """Install and persist the user's Supabase Auth tokens in their Streamlit session."""
    if not session or not session.access_token or not session.refresh_token:
        raise ValueError("Supabase did not return a valid login session.")

    client = get_supabase()
    client.auth.set_session(session.access_token, session.refresh_token)
    st.session_state["access_token"] = session.access_token
    st.session_state["refresh_token"] = session.refresh_token
    st.session_state["_supabase_client"] = client


def clear_auth_session() -> None:
    """Sign out and remove all authentication state for this browser session."""
    client = st.session_state.get("_supabase_client")
    if client is not None:
        try:
            client.auth.sign_out()
        except Exception:
            # Local state must still be cleared when a remote token has expired.
            pass

    for key in ("access_token", "refresh_token", "user_id", "_supabase_client"):
        st.session_state.pop(key, None)


def initialize_database() -> bool:
    """Compatibility helper; create tables by running database.sql in Supabase."""
    return True
