
"""GreenSwap buyer and seller request management."""

import streamlit as st

from database import supabase


def get_listing_title(request: dict) -> str:

    listing_id = request.get("listing_id")

    if listing_id:

        result = (
            supabase.table("listings")
            .select("title")
            .eq("id", listing_id)
            .limit(1)
            .execute()
        )

        rows = result.data or []

        return rows[0]["title"] if rows else "Product"

    food_listing_id = request.get("food_listing_id")

    if food_listing_id:

        result = (
            supabase.table("food_listings")
            .select("title")
            .eq("id", food_listing_id)
            .limit(1)
            .execute()
        )

        rows = result.data or []

        return rows[0]["title"] if rows else "Food listing"

    return "Listing"


def get_user_name(user_id: str) -> str:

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


def _run_transition(function_name: str, request_id: str):

    return supabase.rpc(
        function_name,
        {"p_request_id": request_id},
    ).execute()


def _status_badge(status: str):

    colors = {
        "pending": "🟡",
        "accepted": "🟢",
        "declined": "🔴",
        "completed": "✅",
        "cancelled": "⚪",
    }

    return f"{colors.get(status, '🔵')} {status.title()}"


def show(user: dict):

    st.title("📋 My Orders & Requests")

    st.write(
        "Manage your purchase requests and product exchanges."
    )

    st.divider()

    incoming_tab, sent_tab = st.tabs(
        ["📥 Requests received", "🛒 My orders"]
    )

    # ==================================================
    # SELLER: REQUESTS RECEIVED
    # ==================================================

    with incoming_tab:

        st.subheader("Purchase requests from buyers")

        try:

            response = (
                supabase.table("requests")
                .select("*")
                .eq("owner_id", user["id"])
                .order("created_at", desc=True)
                .execute()
            )

            incoming = response.data or []

        except Exception as error:

            st.error(
                f"Could not load received requests: {error}"
            )

            incoming = []

        if not incoming:

            st.info(
                "You have not received any purchase requests yet."
            )

        for request in incoming:

            try:

                title = get_listing_title(request)

                buyer_name = get_user_name(
                    request["requester_id"]
                )

                status = request.get("status", "pending")

                with st.container(border=True):

                    st.subheader(title)

                    st.write(
                        f"**Buyer:** {buyer_name}"
                    )

                    st.write(
                        f"**Status:** {_status_badge(status)}"
                    )

                    if request.get("message"):

                        st.caption(
                            f"Buyer's message: {request['message']}"
                        )

                    st.caption(
                        f"Request ID: {request['id']}"
                    )

                    # --------------------------------------
                    # ACCEPT / DECLINE
                    # --------------------------------------

                    if status == "pending":

                        accept_col, decline_col = st.columns(2)

                        with accept_col:

                            if st.button(
                                "✅ Accept request",
                                key=f"accept_{request['id']}",
                                use_container_width=True,
                            ):

                                try:

                                    _run_transition(
                                        "accept_request",
                                        request["id"],
                                    )

                                    st.success(
                                        "Request accepted. Product reserved."
                                    )

                                    st.rerun()

                                except Exception as error:

                                    st.error(
                                        f"Could not accept request: {error}"
                                    )

                        with decline_col:

                            if st.button(
                                "❌ Decline request",
                                key=f"decline_{request['id']}",
                                use_container_width=True,
                            ):

                                try:

                                    _run_transition(
                                        "decline_request",
                                        request["id"],
                                    )

                                    st.success(
                                        "Request declined."
                                    )

                                    st.rerun()

                                except Exception as error:

                                    st.error(
                                        f"Could not decline request: {error}"
                                    )

                    # --------------------------------------
                    # COMPLETE EXCHANGE
                    # --------------------------------------

                    elif status == "accepted":

                        st.info(
                            "Coordinate the product handover with the buyer."
                        )

                        if st.button(
                            "Mark exchange completed",
                            key=f"complete_{request['id']}",
                            use_container_width=True,
                        ):

                            try:

                                _run_transition(
                                    "complete_request",
                                    request["id"],
                                )

                                st.success(
                                    "Exchange completed successfully!"
                                )

                                st.rerun()

                            except Exception as error:

                                st.error(
                                    f"Could not complete exchange: {error}"
                                )

                    elif status == "completed":

                        st.success(
                            "This exchange has been completed."
                        )

                    elif status == "declined":

                        st.error(
                            "This request was declined."
                        )

                    elif status == "cancelled":

                        st.caption(
                            "The buyer cancelled this request."
                        )

            except Exception as error:

                st.error(
                    f"Could not display incoming request: {error}"
                )

    # ==================================================
    # BUYER: REQUESTS SENT
    # ==================================================

    with sent_tab:

        st.subheader("My purchase requests")

        try:

            response = (
                supabase.table("requests")
                .select("*")
                .eq("requester_id", user["id"])
                .order("created_at", desc=True)
                .execute()
            )

            sent = response.data or []

        except Exception as error:

            st.error(
                f"Could not load your orders: {error}"
            )

            sent = []

        if not sent:

            st.info(
                "You haven't requested any products yet. "
                "Visit the Marketplace to discover products."
            )

        for request in sent:

            try:

                title = get_listing_title(request)

                seller_name = get_user_name(
                    request["owner_id"]
                )

                status = request.get("status", "pending")

                with st.container(border=True):

                    st.subheader(title)

                    st.write(
                        f"**Seller:** {seller_name}"
                    )

                    st.write(
                        f"**Order status:** {_status_badge(status)}"
                    )

                    if request.get("message"):

                        st.caption(
                            f"Your message: {request['message']}"
                        )

                    if status == "pending":

                        st.info(
                            "Waiting for the seller to respond."
                        )

                        if st.button(
                            "Cancel request",
                            key=f"cancel_{request['id']}",
                        ):

                            try:

                                _run_transition(
                                    "cancel_request",
                                    request["id"],
                                )

                                st.success(
                                    "Your request has been cancelled."
                                )

                                st.rerun()

                            except Exception as error:

                                st.error(
                                    f"Could not cancel request: {error}"
                                )

                    elif status == "accepted":

                        st.success(
                            "The seller accepted your request!"
                        )

                        st.info(
                            "Contact the seller through your "
                            "approved contact method to arrange handover."
                        )

                    elif status == "declined":

                        st.warning(
                            "The seller declined your request."
                        )

                    elif status == "completed":

                        st.success(
                            "Your product exchange is complete. Thank you!"
                        )

                    elif status == "cancelled":

                        st.caption(
                            "You cancelled this request."
                        )

                    st.caption(
                        f"Request ID: {request['id']}"
                    )

            except Exception as error:

                st.error(
                    f"Could not display your order: {error}"
                )

    st.divider()

    st.caption(
        "♻️ GreenSwap | Reuse • Share • Reduce Waste"
    )
