"""Food donation offer creation and discovery."""

from datetime import date

import streamlit as st

from database import supabase


def _profile_name(user_id: str) -> str:
    try:
        result = supabase.table("public_profiles").select("name").eq("id", user_id).limit(1).execute()
        rows = result.data or []
        return rows[0]["name"] if rows else "GreenSwap User"
    except Exception:
        return "GreenSwap User"


def show(user: dict) -> None:
    st.subheader("Surplus Food Sharing")
    st.info("Please share accurate ingredients, allergens, storage conditions and safe pickup details. Do not offer food that is unsafe to consume.")

    with st.expander("＋ Share surplus food"):
        with st.form("food_form", clear_on_submit=True):
            title = st.text_input("Food name", max_chars=180)
            description = st.text_area("Description, ingredients and allergens", max_chars=4000)
            quantity = st.text_input("Quantity", max_chars=100)
            pickup = st.text_input("Pickup location", max_chars=255)
            expiry = st.date_input("Best before / available until", value=date.today(), min_value=date.today())
            submitted = st.form_submit_button("Publish food offer")

        if submitted:
            if len((title or "").strip()) < 2 or not (quantity or "").strip() or len((pickup or "").strip()) < 2:
                st.error("Food name, quantity and pickup location are required.")
            elif expiry < date.today():
                st.error("The availability date cannot be in the past.")
            else:
                try:
                    supabase.table("food_listings").insert({
                        "owner_id": user["id"],
                        "title": title.strip(),
                        "description": (description or "").strip(),
                        "quantity": quantity.strip(),
                        "pickup_location": pickup.strip(),
                        "available_until": expiry.isoformat(),
                    }).execute()
                    st.success("Food offer published!")
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not publish food offer: {error}")

    st.markdown("### Available food donations")
    try:
        response = (
            supabase.table("food_listings")
            .select("*")
            .eq("status", "available")
            .neq("owner_id", user["id"])
            .gte("available_until", date.today().isoformat())
            .order("created_at", desc=True)
            .execute()
        )
        offers = response.data or []
    except Exception as error:
        st.error(f"Could not load food offers: {error}")
        return

    if not offers:
        st.info("No current food offers are available.")
        return

    for offer in offers:
        with st.container(border=True):
            st.markdown(f"### {offer['title']}")
            st.caption(f"Shared by {_profile_name(offer['owner_id'])} · Quantity: {offer['quantity']}")
            if offer.get("description"):
                st.write(offer["description"])
            st.write(f"Pickup: {offer['pickup_location']} · Available until: {offer['available_until']}")
            if st.button("Request food", key=f"request_food_{offer['id']}"):
                try:
                    supabase.table("requests").insert({
                        "food_listing_id": offer["id"],
                        "requester_id": user["id"],
                        "owner_id": offer["owner_id"],
                        "message": "I would like to collect this food.",
                    }).execute()
                    # A database trigger creates the owner's notification.
                    st.success("Food request sent!")
                    st.rerun()
                except Exception as error:
                    message = str(error).lower()
                    if "duplicate" in message or "unique" in message:
                        st.warning("You already have an active request for this food offer.")
                    else:
                        st.error(f"Could not send request: {error}")
