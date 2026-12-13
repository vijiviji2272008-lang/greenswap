
"""GreenSwap marketplace and request-to-buy workflow."""

import streamlit as st

from config import CATEGORIES, ITEM_CONDITIONS, LISTING_TYPES
from database import supabase
from utils.helpers import image_display, save_image


def _profile_name(user_id: str) -> str:
    try:
        result = (
            supabase.table("public_profiles")
            .select("name")
            .eq("id", user_id)
            .limit(1)
            .execute()
        )
        rows = result.data or []
        return rows[0]["name"] if rows else "GreenSwap User"
    except Exception:
        return "GreenSwap User"


def _has_active_request(listing_id: str, requester_id: str) -> bool:
    """Check whether this buyer already has an active request."""

    result = (
        supabase.table("requests")
        .select("id")
        .eq("listing_id", listing_id)
        .eq("requester_id", requester_id)
        .in_("status", ["pending", "accepted"])
        .limit(1)
        .execute()
    )

    return bool(result.data)


def _create_request(item: dict, user: dict, message: str):
    """Create a purchase request for an available product."""

    # Confirm the product is still available.
    current = (
        supabase.table("listings")
        .select("id,owner_id,status")
        .eq("id", item["id"])
        .limit(1)
        .execute()
    )

    listings = current.data or []

    if not listings or listings[0]["status"] != "available":
        raise ValueError("This product is no longer available.")

    if listings[0]["owner_id"] == user["id"]:
        raise ValueError("You cannot request your own product.")

    if _has_active_request(item["id"], user["id"]):
        raise ValueError("You already have an active request for this product.")

    supabase.table("requests").insert({
        "listing_id": item["id"],
        "requester_id": user["id"],
        "owner_id": item["owner_id"],
        "message": message.strip() or "I would like to request this item.",
    }).execute()


def show(user: dict) -> None:

    st.title("🛍️ Community Marketplace")

    st.write(
        "Discover products shared by your community. "
        "Request an item and arrange an exchange with its owner."
    )

    st.divider()

    # ==================================================
    # CREATE LISTING
    # ==================================================

    with st.expander("＋ List a product", expanded=False):

        with st.form("new_product", clear_on_submit=True):

            title = st.text_input(
                "Product name",
                max_chars=180,
            )

            category = st.selectbox(
                "Category",
                CATEGORIES,
            )

            description = st.text_area(
                "Description",
                max_chars=5000,
            )

            condition = st.selectbox(
                "Condition",
                ITEM_CONDITIONS,
            )

            listing_type = st.selectbox(
                "Offer type",
                LISTING_TYPES,
            )

            price = st.number_input(
                "Price (₹; required only for sale)",
                min_value=0.0,
                step=10.0,
            )

            photo = st.file_uploader(
                "Product photo (optional)",
                type=["jpg", "jpeg", "png", "webp"],
            )

            submitted = st.form_submit_button(
                "Publish listing",
                use_container_width=True,
            )

        if submitted:

            if len((title or "").strip()) < 3:
                st.error("Product name must contain at least 3 characters.")

            elif len((description or "").strip()) < 10:
                st.error("Description must contain at least 10 characters.")

            elif listing_type == "Sale" and price <= 0:
                st.error("Enter a price greater than ₹0.")

            else:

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

                    st.success("Your product has been published!")

                    st.rerun()

                except Exception as error:

                    st.error(f"Could not publish product: {error}")

    st.divider()

    # ==================================================
    # AVAILABLE PRODUCTS
    # ==================================================

    st.subheader("🌱 Available products")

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

        st.info("No available products yet. Please check again later.")
        return

    for item in items:

        with st.container(border=True):

            image_col, details_col = st.columns([1, 2])

            with image_col:

                image_display(item.get("image_path"))

            with details_col:

                st.subheader(item.get("title", "Product"))

                owner_name = _profile_name(item["owner_id"])

                st.caption(
                    f"{item.get('category', 'Other')} · "
                    f"{item.get('item_condition', 'Not specified')} · "
                    f"{item.get('listing_type', 'Offer')} · "
                    f"Seller: {owner_name}"
                )

                st.write(item.get("description", ""))

                if item.get("listing_type") == "Sale":

                    st.markdown(
                        f"### ₹{float(item.get('price') or 0):,.2f}"
                    )

                else:

                    st.success("Available for free")

                # ------------------------------------------
                # REQUEST TO BUY
                # ------------------------------------------

                request_key = f"request_product_{item['id']}"

                with st.expander("🛒 Request this product"):

                    with st.form(f"request_form_{item['id']}"):

                        buyer_message = st.text_area(
                            "Message to seller",
                            value="I would like to request this item.",
                            key=f"buyer_message_{item['id']}",
                            max_chars=1000,
                        )

                        request_submitted = st.form_submit_button(
                            "Send purchase request",
                            use_container_width=True,
                        )

                    if request_submitted:

                        try:

                            _create_request(
                                item,
                                user,
                                buyer_message,
                            )

                            st.success(
                                "Your request has been sent to the seller!"
                            )

                            st.info(
                                "You can track its status under My requests."
                            )

                            st.rerun()

                        except ValueError as error:

                            st.warning(str(error))

                        except Exception as error:

                            error_message = str(error).lower()

                            if (
                                "duplicate" in error_message
                                or "unique" in error_message
                            ):

                                st.warning(
                                    "You already have an active request "
                                    "for this product."
                                )

                            else:

                                st.error(
                                    f"Request failed: {error}"
                                )

    st.divider()

    st.caption(
        "♻️ GreenSwap | Reuse • Share • Reduce Waste"
    )
