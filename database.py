import streamlit as st
from supabase import create_client, Client


def get_supabase() -> Client:
    """
    Return a Supabase client isolated to the current Streamlit session.
    Never share authenticated clients between users.
    """

    if "_supabase_client" not in st.session_state:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]

        client = create_client(url, key)

        access_token = st.session_state.get("access_token")
        refresh_token = st.session_state.get("refresh_token")

        if access_token and refresh_token:
            client.auth.set_session(
                access_token,
                refresh_token
            )

        st.session_state["_supabase_client"] = client

    return st.session_state["_supabase_client"]


class SupabaseProxy:
    """
    Provides the existing supabase.table(...) interface
    while resolving the client separately for each session.
    """

    def __getattr__(self, name):
        return getattr(get_supabase(), name)


supabase = SupabaseProxy()


def set_auth_session(session):
    """
    Save the authenticated user's tokens and establish
    their Supabase Auth session.
    """

    client = get_supabase()

    client.auth.set_session(
        session.access_token,
        session.refresh_token
    )

    st.session_state["access_token"] = session.access_token
    st.session_state["refresh_token"] = session.refresh_token


def clear_auth_session():
    """
    Clear the current user's authentication session.
    """

    client = get_supabase()

    try:
        client.auth.sign_out()
    except Exception:
        pass

    st.session_state.pop("access_token", None)
    st.session_state.pop("refresh_token", None)
    st.session_state.pop("_supabase_client", None)


def initialize_database():
    """Supabase tables are managed through the Supabase dashboard."""
    return True


def execute(query, params=None, fetch=None):
    """Legacy SQL compatibility is not available with Supabase client."""
    raise NotImplementedError(
        "This function uses SQL syntax and must be converted "
        "to Supabase queries."
    )
