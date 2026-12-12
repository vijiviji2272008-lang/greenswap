"""Administrator-only user and listing management."""

from uuid import UUID

import streamlit as st

from database import supabase


def show(user: dict) -> None:
    if user.get("role") != "admin":
        st.error("Administrator access required.")
        return

    st.subheader("🛡️ Admin Dashboard")
    st.markdown("### User management")
    try:
        response = (
            supabase.table("users")
            .select("id,name,email,phone,role,status,created_at")
            .order("created_at", desc=True)
            .execute()
        )
        users = response.data or []
        st.dataframe(users, use_container_width=True, hide_index=True)
    except Exception as error:
        st.error(f"Could not load users: {error}")

    st.markdown("### Manage user account")
    with st.form("user_admin_form"):
        target_user_id = st.text_input("Enter user UUID")
        status = st.selectbox("Set account status", ["active", "suspended"])
        submitted = st.form_submit_button("Update account")

    if submitted:
        try:
            parsed_id = str(UUID(target_user_id.strip()))
            if parsed_id == str(user["id"]):
                raise ValueError("You cannot change your own account status.")
            supabase.rpc("admin_set_user_status", {
                "p_user_id": parsed_id,
                "p_status": status,
            }).execute()
            st.success("User account updated.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"Could not update account: {error}")

    st.markdown("### Listing moderation")
    try:
        response = (
            supabase.table("listings")
            .select("id,title,owner_id,status,created_at")
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        )
        listings = response.data or []
        if listings:
            st.dataframe(listings, use_container_width=True, hide_index=True)
        else:
            st.info("No product listings available.")
    except Exception as error:
        st.error(f"Could not load listings: {error}")
