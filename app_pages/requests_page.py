
"""GreenSwap buyer and seller request management with private chat."""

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


# ==================================================
# CHAT FUNCTIONS
# ==================================================

def open_chat(request_id: str):
    st.session_state["active_chat_request_id"] = request_id


def close_chat():
    st.session_state.pop("active_chat_request_id", None)


def show_chat(user: dict):
    """Display the private conversation for an accepted request."""

    request_id = st.session_state.get("active_chat_request_id")

    if not request_id:
        return

    st.divider()
    st.subheader("💬 GreenSwap Chat")

    try:
        request_result = (
            supabase.table("requests")
            .select("*")
            .eq("id", request_id)
            .limit(1)
            .execute()
        )

        requests = request_result.data or []

        if not requests:
            st.error("Request not found.")
            close_chat()
            return

        request = requests[0]
        current_user_id = user["id"]

        if current_user_id == request["requester_id"]:
            other_user_id = request["owner_id"]
        elif current_user_id == request["owner_id"]:
            other_user_id = request["requester_id"]
        else:
            st.error("You are not a participant in this conversation.")
            close_chat()
            return

        status = request.get("status", "")

        if status not in ("accepted", "completed"):
            st.warning("Chat is available after a request is accepted.")
            return

        other_name = get_user_name(other_user_id)
        st.write(f"Conversation with **{other_name}**")
        st.caption(f"Request: {get_listing_title(request)}")

        close_col, refresh_col = st.columns(2)

        with close_col:
            if st.button("Close chat", key="close_chat"):
                close_chat()
                st.rerun()

        with refresh_col:
            if st.button("Refresh messages", key="refresh_chat"):
                st.rerun()

        # Load messages. RLS restricts access to participants.
        messages_result = (
            supabase.table("messages")
            .select("*")
            .eq("request_id", request_id)
            .order("created_at", desc=False)
            .execute()
        )

        messages = messages_result.data or []

        st.markdown("#### Conversation")

        if not messages:
            st.info("No messages yet. Start the conversation!")

        for msg in messages:
            is_own_message = msg["sender_id"] == current_user_id

            with st.chat_message(
                "user" if is_own_message else "assistant"
            ):
                st.write("**You**" if is_own_message else f"**{other_name}**")
                st.write(msg["message"])

                if msg.get("created_at"):
                    st.caption(msg["created_at"])

        # Send messages only while the request is accepted.
        if status == "accepted":
            with st.form(
                key=f"chat_form_{request_id}",
                clear_on_submit=True,
            ):
                new_message = st.text_area(
                    "Your message",
                    max_chars=2000,
                    placeholder="Write a message to the other user...",
                )

                send_button = st.form_submit_button(
                    "📨 Send message",
                    use_container_width=True,
                )

                if send_button:
                    clean_message = new_message.strip()

                    if not clean_message:
                        st.warning("Please enter a message.")
                    else:
                        try:
                            supabase.table("messages").insert({
                                "request_id": request_id,
                                "sender_id": current_user_id,
                                "receiver_id": other_user_id,
                                "message": clean_message,
                            }).execute()

                            st.success("Message sent!")
                            st.rerun()

                        except Exception as error:
                            st.error(f"Could not send message: {error}")

        else:
            st.info(
                "This request is completed. You can view previous messages, "
                "but cannot send new ones."
            )

    except Exception as error:
        st.error(f"Could not load chat: {error}")

    st.divider()


# ==================================================
# MAIN REQUEST PAGE
# ==================================================

def show(user: dict):

    st.title("📋 My Orders & Requests")

    st.write(
        "Manage your purchase requests, exchanges and conversations."
    )

    # Show an open conversation above the request tabs.
    show_chat(user)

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
            st.error(f"Could not load received requests: {error}")
            incoming = []

        if not incoming:
            st.info("You have not received any purchase requests yet.")

        for request in incoming:
            try:
                title = get_listing_title(request)
                buyer_name = get_user_name(request["requester_id"])
                status = request.get("status", "pending")

                with st.container(border=True):

                    st.subheader(title)
                    st.write(f"**Buyer:** {buyer_name}")
                    st.write(f"**Status:** {_status_badge(status)}")

                    if request.get("message"):
                        st.caption(
                            f"Buyer's message: {request['message']}"
                        )

                    st.caption(f"Request ID: {request['id']}")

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
                                    st.success("Request accepted.")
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
                                    st.success("Request declined.")
                                    st.rerun()
                                except Exception as error:
                                    st.error(
                                        f"Could not decline request: {error}"
                                    )

                    elif status == "accepted":

                        st.success("You accepted this request.")

                        if st.button(
                            "💬 Chat with buyer",
                            key=f"seller_chat_{request['id']}",
                            use_container_width=True,
                        ):
                            open_chat(request["id"])
                            st.rerun()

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
                                st.success("Exchange completed!")
                                st.rerun()
                            except Exception as error:
                                st.error(
                                    f"Could not complete exchange: {error}"
                                )

                    elif status == "completed":
                        st.success("This exchange has been completed.")

                        if st.button(
                            "💬 View conversation",
                            key=f"seller_view_chat_{request['id']}",
                        ):
                            open_chat(request["id"])
                            st.rerun()

                    elif status == "declined":
                        st.error("This request was declined.")

                    elif status == "cancelled":
                        st.caption("The buyer cancelled this request.")

            except Exception as error:
                st.error(f"Could not display incoming request: {error}")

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
            st.error(f"Could not load your orders: {error}")
            sent = []

        if not sent:
            st.info(
                "You haven't requested any products yet. "
                "Visit the Marketplace to discover products."
            )

        for request in sent:
            try:
                title = get_listing_title(request)
                seller_name = get_user_name(request["owner_id"])
                status = request.get("status", "pending")

                with st.container(border=True):

                    st.subheader(title)
                    st.write(f"**Seller:** {seller_name}")
                    st.write(
                        f"**Order status:** {_status_badge(status)}"
                    )

                    if request.get("message"):
                        st.caption(
                            f"Your message: {request['message']}"
                        )

                    if status == "pending":

                        st.info("Waiting for the seller to respond.")

                        if st.button(
                            "Cancel request",
                            key=f"cancel_{request['id']}",
                        ):
                            try:
                                _run_transition(
                                    "cancel_request",
                                    request["id"],
                                )
                                st.success("Your request has been cancelled.")
                                st.rerun()
                            except Exception as error:
                                st.error(
                                    f"Could not cancel request: {error}"
                                )

                    elif status == "accepted":

                        st.success("The seller accepted your request!")

                        if st.button(
                            "💬 Chat with seller",
                            key=f"buyer_chat_{request['id']}",
                            use_container_width=True,
                        ):
                            open_chat(request["id"])
                            st.rerun()

                    elif status == "declined":
                        st.warning("The seller declined your request.")

                    elif status == "completed":

                        st.success("Your product exchange is complete.")

                        if st.button(
                            "💬 View conversation",
                            key=f"buyer_view_chat_{request['id']}",
                        ):
                            open_chat(request["id"])
                            st.rerun()

                    elif status == "cancelled":
                        st.caption("You cancelled this request.")

                    st.caption(f"Request ID: {request['id']}")

            except Exception as error:
                st.error(f"Could not display your order: {error}")

    st.divider()

    st.caption("♻️ GreenSwap | Reuse • Share • Reduce Waste")
