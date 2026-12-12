"""Marketplace listing creation and discovery."""

import streamlit as st

from config import CATEGORIES, ITEM_CONDITIONS, LISTING_TYPES
from database import supabase
from utils.helpers import image_display, save_image


def _profile_name(user_id: str) -> str:
    try:
        result = supabase.table("public_profiles").select("name").eq("id", user_id).limit(1).execute()
        rows = result.data or []
        return rows[0]["name"] if rows else "GreenSwap User"
    except Exception:
        return "GreenSwap User"


def show(user: dict) -> None:
    st.subheader("Community Marketplace")

    with st.expander("＋ List a product"):
        with st.form("new_product", clear_on_submit=True):
            title = st.text_input("Product name", max_chars=180)
            category = st.selectbox("Category", CATEGORIES)
            description = st.text_area("Description", max_chars=5000)
            condition = st.selectbox("Condition", ITEM_CONDITIONS)
            listing_type = st.selectbox("Offer type", LISTING_TYPES)
            price = st.number_input("Price (₹; required only for sale)", min_value=0.0, step=10.0)
            photo = st.file_uploader("Photo (optional)", type=["jpg", "jpeg", "png", "webp"])
            submitted = st.form_submit_button("Publish listing")

        if submitted:
            if len((title or "").strip()) < 3 or len((description or "").strip()) < 10:
                st.error("Add a title (at least 3 characters) and description (at least 10 characters).")
            elif listing_type == "Sale" and price <= 0:
                st.error("Enter a price greater than ₹0 for a sale listing.")
            else:
                image_path = None
                try:
                    image_path = save_image(photo)
                    supabase.table("listings").insert({
                        "owner_id": user["id"],
                        "title": title.strip(),
                        "category": category,
                        "description": description.strip(),
                        "item_condition": condition,
                        "listing_type": listing_type,
                        "price": float(price) if listing_type == "Sale" else 0,
                        "image_path": image_path,
                    }).execute()
                    st.success("Your listing is live!")
                    st.rerun()
                except Exception as error:
                    # A locally saved image may remain if the database insert fails.
                    st.error(f"Could not publish listing: {error}")

    st.markdown("### Available products")
    try:
        response = (
            supabase.table("listings")
            .select("*")
            .eq("status", "available")
            .neq("owner_id", user["id"])
            .order("created_at", desc=True)
            .execute()
        )
        items = response.data or []
    except Exception as error:
        st.error(f"Could not load products: {error}")
        return

    if not items:
        st.info("No available products yet.")
        return

    for item in items:
        with st.container(border=True):
            image_col, details_col = st.columns([1, 2])
            with image_col:
                image_display(item.get("image_path"))
            with details_col:
                st.markdown(f"### {item['title']}")
                owner_name = _profile_name(item["owner_id"])
                st.caption(f"{item['category']} · {item['item_condition']} · {item['listing_type']} · by {owner_name}")
                st.write(item["description"])
                if item["listing_type"] == "Sale":
                    st.write(f"**₹{float(item['price']):,.2f}**")
                if st.button("Request item", key=f"request_product_{item['id']}"):
                    try:
                        supabase.table("requests").insert({
                            "listing_id": item["id"],
                            "requester_id": user["id"],
                            "owner_id": item["owner_id"],
                            "message": "I would like this item.",
                        }).execute()
                        # A database trigger creates the owner's notification.
                        st.success("Request sent!")
                        st.rerun()
                    except Exception as error:
                        message = str(error).lower()
                        if "duplicate" in message or "unique" in message:
                            st.warning("You already have an active request for this item.")
                        else:
                            st.error(f"Request failed: {error}")
