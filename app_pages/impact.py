"""Display completed sharing and receiving activity."""

import streamlit as st

from database import supabase


def show(user: dict) -> None:
    st.subheader("🌍 Community Impact")
    try:
        result = supabase.table("impact_events").select("event_type").eq("user_id", user["id"]).execute()
        events = result.data or []
    except Exception as error:
        st.error(f"Could not load impact statistics: {error}")
        return

    shared = sum(1 for event in events if event.get("event_type") == "shared")
    received = sum(1 for event in events if event.get("event_type") == "received")
    col1, col2 = st.columns(2)
    col1.metric("🌱 Items shared", shared)
    col2.metric("♻️ Items received", received)
    st.caption("These are counts of completed GreenSwap requests, not independently verified carbon or waste savings.")

    st.markdown("### Recent activity")
    try:
        result = (
            supabase.table("impact_events")
            .select("event_type,item_type,item_id,notes,created_at")
            .eq("user_id", user["id"])
            .order("created_at", desc=True)
            .limit(50)
            .execute()
        )
        history = result.data or []
    except Exception as error:
        st.error(f"Could not load activity history: {error}")
        return

    if history:
        st.dataframe(history, use_container_width=True, hide_index=True)
    else:
        st.info("No completed exchanges recorded yet. Complete a request to start tracking your activity.")
