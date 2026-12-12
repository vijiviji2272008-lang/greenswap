"""Requests received and sent by the current GreenSwap user."""

import streamlit as st

from database import supabase


def get_listing_title(request: dict) -> str:
    if request.get("listing_id"):
        table_name, item_id = "listings", request["listing_id"]
    elif request.get("food_listing_id"):
        table_name, item_id = "food_listings", request["food_listing_id"]
    else:
        return "Listing"
    result = supabase.table(table_name).select("title").eq("id", item_id).limit(1).execute()
    rows = result.data or []
    return rows[0]["title"] if rows else "Listing"


def get_user_name(user_id: str) -> str:
    result = supabase.table("public_profiles").select("name").eq("id", user_id).limit(1).execute()
    rows = result.data or []
    return rows[0]["name"] if rows else "GreenSwap User"


def _run_transition(function_name: str, request_id: str) -> None:
    supabase.rpc(function_name, {"p_request_id": request_id}).execute()


def show(user: dict) -> None:
    st.subheader("My Requests")

    st.markdown("#### Requests received")
    try:
        response = supabase.table("requests").select("*").eq("owner_id", user["id"]).order("created_at", desc=True).execute()
        incoming = response.data or []
    except Exception as error:
        st.error(f"Could not load received requests: {error}")
        return

    if not incoming:
        st.info("You have not received any requests.")

    for request in incoming:
        try:
            title = get_listing_title(request)
            requester_name = get_user_name(request["requester_id"])
            with st.container(border=True):
                st.write(f"**{title}** — from {requester_name} · Status: **{request['status']}**")
                if request.get("message"):
                    st.caption(request["message"])

                if request["status"] == "pending":
                    accept_col, decline_col = st.columns(2)
                    if accept_col.button("Accept", key=f"accept_{request['id']}"):
                        try:
                            _run_transition("accept_request", request["id"])
                            st.success("Request accepted and item reserved.")
                            st.rerun()
                        except Exception as error:
                            st.error(f"Could not accept request: {error}")
                    if decline_col.button("Decline", key=f"decline_{request['id']}"):
                        try:
                            _run_transition("decline_request", request["id"])
                            st.success("Request declined.")
                            st.rerun()
                        except Exception as error:
                            st.error(f"Could not decline request: {error}")

                elif request["status"] == "accepted":
                    if st.button("Mark completed", key=f"complete_{request['id']}"):
                        try:
                            _run_transition("complete_request", request["id"])
                            st.success("Exchange marked completed. Impact history updated.")
                            st.rerun()
                        except Exception as error:
                            st.error(f"Could not complete request: {error}")
        except Exception as error:
            st.error(f"Could not display request: {error}")

    st.markdown("#### Requests you sent")
    try:
        response = supabase.table("requests").select("*").eq("requester_id", user["id"]).order("created_at", desc=True).execute()
        sent = response.data or []
    except Exception as error:
        st.error(f"Could not load your requests: {error}")
        return

    if not sent:
        st.info("You have not sent any requests.")
    for request in sent:
        try:
            title = get_listing_title(request)
            owner_name = get_user_name(request["owner_id"])
            st.write(f"• **{title}** — {request['status']} · owner: {owner_name}")
        except Exception as error:
            st.error(f"Could not display sent request: {error}")
