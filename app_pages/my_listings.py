"""Manage product listings and food offers created by the signed-in user."""

import streamlit as st

from database import supabase


def _remove_listing(table_name: str, item_id: str, owner_id: str) -> None:
    result = (
        supabase.table(table_name)
        .update({"status": "removed"})
        .eq("id", item_id)
        .eq("owner_id", owner_id)
        .eq("status", "available")
        .execute()
    )
    if not result.data:
        raise ValueError("This listing is no longer available to remove.")


def show(user: dict) -> None:
    st.subheader("My Listings")

    st.markdown("#### 🛍️ My products")
    try:
        response = supabase.table("listings").select("*").eq("owner_id", user["id"]).order("created_at", desc=True).execute()
        products = response.data or []
    except Exception as error:
        st.error(f"Could not load product listings: {error}")
        products = []

    if not products:
        st.info("You have not published any products yet.")
    for item in products:
        with st.container(border=True):
            st.write(f"**{item['title']}** · Status: **{item['status']}**")
            if item["status"] == "available" and st.button("Remove listing", key=f"remove_product_{item['id']}"):
                try:
                    _remove_listing("listings", item["id"], user["id"])
                    st.success("Product listing removed.")
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not remove listing: {error}")

    st.markdown("#### 🍱 My food offers")
    try:
        response = supabase.table("food_listings").select("*").eq("owner_id", user["id"]).order("created_at", desc=True).execute()
        foods = response.data or []
    except Exception as error:
        st.error(f"Could not load food offers: {error}")
        foods = []

    if not foods:
        st.info("You have not published any food offers yet.")
    for item in foods:
        with st.container(border=True):
            st.write(f"**{item['title']}** · Status: **{item['status']}** · Available until: {item['available_until']}")
            if item["status"] == "available" and st.button("Remove food offer", key=f"remove_food_{item['id']}"):
                try:
                    _remove_listing("food_listings", item["id"], user["id"])
                    st.success("Food offer removed.")
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not remove food offer: {error}")
