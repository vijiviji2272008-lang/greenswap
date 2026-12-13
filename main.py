
"""
GreenSwap - Sustainable Product Exchange and Donation Platform
Main Streamlit application.
"""

from datetime import date

import streamlit as st

from authentication import (
    current_user,
    login_user,
    logout_user,
    register_user,
)

from database import supabase


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="GreenSwap | Sustainable Marketplace",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# CUSTOM CSS
# ==================================================

def load_css():

    st.markdown(
        """
        <style>

        @import url(
            'https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap'
        );

        html, body, [class*="css"] {
            font-family: 'Poppins', sans-serif;
        }

        .stApp {
            background-color: #F0F7F2;
            color: #263B33;
        }

        .block-container {
            padding-top: 2rem;
            max-width: 1200px;
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(
                180deg,
                #123D32,
                #176B4A
            );
        }

        section[data-testid="stSidebar"] * {
            color: white;
        }

        h1, h2, h3 {
            color: #145A43;
            font-weight: 700;
        }

        .stButton button,
        .stFormSubmitButton button {
            background-color: #21865A;
            color: white;
            border-radius: 10px;
            border: none;
            font-weight: 600;
        }

        .stButton button:hover,
        .stFormSubmitButton button:hover {
            background-color: #145A43;
            color: white;
        }

        div[data-testid="stMetric"] {
            background: white;
            padding: 18px;
            border-radius: 14px;
            border: 1px solid #E2EBDF;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


# ==================================================
# NAVIGATION STATE
# ==================================================

def navigate_to(page_name):
    """
    Update navigation from a button callback.

    Callbacks execute before Streamlit reruns the script,
    so widget state can safely be synchronized here.
    """

    st.session_state["nav_page"] = page_name
    st.session_state["sidebar_navigation"] = page_name


def sync_sidebar_navigation():
    """Synchronize the sidebar selection with application navigation."""

    st.session_state["nav_page"] = st.session_state[
        "sidebar_navigation"
    ]


# ==================================================
# HEADER
# ==================================================

def render_header():

    st.title("♻️ GreenSwap")

    st.subheader(
        "Give unused products a second life."
    )

    st.write(
        "Discover, exchange, sell and donate unused products. "
        "Together, let's build a cleaner and greener planet."
    )

    st.divider()


# ==================================================
# LOGIN AND REGISTRATION
# ==================================================

def login_view():

    render_header()

    _, center, _ = st.columns([1, 1.5, 1])

    with center:

        st.subheader("Welcome to GreenSwap")

        login_tab, register_tab = st.tabs(
            ["🔐 Login", "✨ Create account"]
        )

        # ------------------------------------------
        # LOGIN
        # ------------------------------------------

        with login_tab:

            with st.form("login_form"):

                login_email = st.text_input(
                    "Email address",
                    key="login_email",
                )

                login_password = st.text_input(
                    "Password",
                    type="password",
                    key="login_password",
                )

                login_submitted = st.form_submit_button(
                    "Login to GreenSwap",
                    use_container_width=True,
                )

            if login_submitted:

                try:

                    user = login_user(
                        login_email,
                        login_password,
                    )

                    if user:

                        # Set navigation before the sidebar widget
                        # is created on the next application run.

                        st.session_state["nav_page"] = "Dashboard"
                        st.session_state["sidebar_navigation"] = "Dashboard"

                        st.success(
                            f"Welcome back, {user.get('name', 'User')}!"
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Login failed. Please check your credentials."
                        )

                except Exception as error:

                    st.error(
                        f"Login error: {error}"
                    )

        # ------------------------------------------
        # REGISTRATION
        # ------------------------------------------

        with register_tab:

            with st.form("register_form"):

                name = st.text_input(
                    "Full name",
                    key="register_name",
                )

                email = st.text_input(
                    "Email address",
                    key="register_email",
                )

                phone = st.text_input(
                    "Phone number (optional)",
                    key="register_phone",
                )

                password = st.text_input(
                    "Create password",
                    type="password",
                    key="register_password",
                )

                confirm = st.text_input(
                    "Confirm password",
                    type="password",
                    key="confirm_password",
                )

                register_submitted = st.form_submit_button(
                    "Create account",
                    use_container_width=True,
                )

            if register_submitted:

                if password != confirm:

                    st.error("Passwords do not match.")

                else:

                    try:

                        result = register_user(
                            name,
                            email,
                            password,
                            phone,
                        )

                        if result.get("requires_email_confirmation"):

                            st.success(
                                "Account created successfully! "
                                "Please confirm your email before logging in."
                            )

                        else:

                            st.success(
                                "Your GreenSwap account has been created!"
                            )

                            st.rerun()

                    except Exception as error:

                        st.error(
                            f"Registration error: {error}"
                        )

    st.divider()

    st.caption(
        "♻️ GreenSwap | Reuse • Share • Reduce Waste"
    )


# ==================================================
# NOTIFICATIONS
# ==================================================

def show_notifications(user):

    st.subheader("🔔 Recent notifications")

    try:

        response = (
            supabase.table("notifications")
            .select(
                "id,title,message,created_at,is_read"
            )
            .eq("user_id", user["id"])
            .order("created_at", desc=True)
            .limit(10)
            .execute()
        )

        notifications = response.data or []

    except Exception as error:

        st.warning(
            f"Could not load notifications: {error}"
        )

        return

    if not notifications:

        st.info("You have no notifications yet.")

        return

    for notification in notifications:

        with st.container(border=True):

            st.markdown(
                f"**{notification['title']}**"
            )

            st.write(
                notification["message"]
            )

            st.caption(
                str(notification["created_at"])
            )

            if not notification["is_read"]:

                if st.button(
                    "Mark as read",
                    key=f"read_notification_{notification['id']}",
                ):

                    try:

                        (
                            supabase.table("notifications")
                            .update({"is_read": True})
                            .eq("id", notification["id"])
                            .eq("user_id", user["id"])
                            .execute()
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Could not update notification: {error}"
                        )


# ==================================================
# DASHBOARD
# ==================================================

def dashboard(user):

    st.title("🌿 GreenSwap Dashboard")

    st.subheader(
        "Give Things a Second Life."
    )

    st.write(
        "Discover, exchange, sell and donate unused products. "
        "Together, let's build a cleaner and greener planet."
    )

    st.success(
        f"Welcome to GreenSwap, {user.get('name', 'User')}!"
    )

    st.divider()

    # ------------------------------------------
    # DASHBOARD STATISTICS
    # ------------------------------------------

    st.subheader("Your GreenSwap Overview")

    col1, col2, col3 = st.columns(3)

    try:

        product_count = (
            supabase.table("listings")
            .select("id", count="exact", head=True)
            .eq("status", "available")
            .execute()
            .count or 0
        )

        food_count = (
            supabase.table("food_listings")
            .select("id", count="exact", head=True)
            .eq("status", "available")
            .gte(
                "available_until",
                date.today().isoformat(),
            )
            .execute()
            .count or 0
        )

        request_count = (
            supabase.table("requests")
            .select("id", count="exact", head=True)
            .eq("requester_id", user["id"])
            .execute()
            .count or 0
        )

        col1.metric(
            "🛍️ Available products",
            product_count,
        )

        col2.metric(
            "🍱 Available food offers",
            food_count,
        )

        col3.metric(
            "📋 Requests sent",
            request_count,
        )

    except Exception as error:

        st.warning(
            f"Dashboard statistics could not be loaded: {error}"
        )

    st.divider()

    # ------------------------------------------
    # NOTIFICATIONS
    # ------------------------------------------

    show_notifications(user)

    st.divider()

    # ------------------------------------------
    # EXPLORE GREENSWAP
    # ------------------------------------------

    st.subheader("Explore GreenSwap")

    c1, c2, c3 = st.columns(3)

    # MARKETPLACE

    with c1:

        with st.container(border=True):

            st.subheader("🛍️ Marketplace")

            st.write(
                "Discover useful products, exchange items "
                "and find affordable options."
            )

            st.button(
                "Explore marketplace",
                use_container_width=True,
                key="dashboard_marketplace",
                on_click=navigate_to,
                args=("Marketplace",),
            )

    # FOOD SHARING

    with c2:

        with st.container(border=True):

            st.subheader("🍱 Food sharing")

            st.write(
                "Share surplus food and help reduce "
                "avoidable food waste."
            )

            st.button(
                "Explore food sharing",
                use_container_width=True,
                key="dashboard_food",
                on_click=navigate_to,
                args=("Food donations",),
            )

    # COMMUNITY IMPACT

    with c3:

        with st.container(border=True):

            st.subheader("🌎 Community impact")

            st.write(
                "Track completed exchanges and items "
                "shared or received."
            )

            st.button(
                "View impact",
                use_container_width=True,
                key="dashboard_impact",
                on_click=navigate_to,
                args=("Impact",),
            )

    st.divider()

    st.caption(
        "♻️ GreenSwap | Reuse • Share • Reduce Waste"
    )


# ==================================================
# SIDEBAR
# ==================================================

def show_sidebar(user):

    pages = [
        "Dashboard",
        "Marketplace",
        "Food donations",
        "My requests",
        "My listings",
        "Impact",
    ]

    # ------------------------------------------
    # ADMIN ACCESS
    # ------------------------------------------

    if user.get("role") == "admin":

        pages.append("Admin")

    # ------------------------------------------
    # INITIALIZE NAVIGATION BEFORE WIDGET
    # ------------------------------------------

    current_page = st.session_state.get(
        "nav_page",
        "Dashboard",
    )

    if current_page not in pages:

        current_page = "Dashboard"

        st.session_state["nav_page"] = current_page

    # Initialize widget state only before creating
    # the radio widget.

    if st.session_state.get("sidebar_navigation") not in pages:

        st.session_state["sidebar_navigation"] = current_page

    # ------------------------------------------
    # SIDEBAR CONTENT
    # ------------------------------------------

    with st.sidebar:

        st.title("♻️ GreenSwap")

        st.caption(
            "Sustainable Living Platform"
        )

        st.divider()

        st.write(
            f"👤 Welcome, {user.get('name', 'User')}"
        )

        st.radio(
            "Navigation",
            pages,
            key="sidebar_navigation",
            on_change=sync_sidebar_navigation,
            label_visibility="collapsed",
        )

        st.divider()

        st.caption(
            "Small actions create a greener world."
        )

        st.button(
            "🚪 Logout",
            use_container_width=True,
            key="logout_button",
            on_click=logout_user,
        )


# ==================================================
# PAGE ROUTING
# ==================================================

def show_selected_page(user):

    page = st.session_state.get(
        "nav_page",
        "Dashboard",
    )

    try:

        if page == "Dashboard":

            dashboard(user)

        elif page == "Marketplace":

            from app_pages.marketplace import show

            show(user)

        elif page == "Food donations":

            from app_pages.food_donation import show

            show(user)

        elif page == "My requests":

            from app_pages.requests_page import show

            show(user)

        elif page == "My listings":

            from app_pages.my_listings import show

            show(user)

        elif page == "Impact":

            from app_pages.impact import show

            show(user)

        elif page == "Admin":

            # Check authorization before opening Admin.

            if user.get("role") != "admin":

                st.error(
                    "You are not authorized to access this page."
                )

                return

            from app_pages.admin import show

            show(user)

        else:

            st.warning(
                f"Page '{page}' was not found. "
                "Please select a page from the sidebar."
            )

    except Exception as error:

        st.error(
            f"Could not open {page}: {error}"
        )

        st.info(
            "Please check the Streamlit application logs "
            "for the complete error details."
        )


# ==================================================
# MAIN APPLICATION
# ==================================================

def main():

    load_css()

    # ------------------------------------------
    # CHECK AUTHENTICATION
    # ------------------------------------------

    try:

        user = current_user()

    except Exception as error:

        st.error(
            f"Could not verify your GreenSwap session: {error}"
        )

        user = None

    # ------------------------------------------
    # LOGIN / GUEST VIEW
    # ------------------------------------------

    if not user:

        login_view()

        return

    # ------------------------------------------
    # AUTHENTICATED USER VIEW
    # ------------------------------------------

    show_sidebar(user)

    show_selected_page(user)


# ==================================================
# APPLICATION ENTRY POINT
# ==================================================

if __name__ == "__main__":

    main()
