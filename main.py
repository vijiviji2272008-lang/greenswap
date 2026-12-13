"""GreenSwap Streamlit application entry point."""

from datetime import date

import streamlit as st

from authentication import (
    current_user,
    login_user,
    logout_user,
    register_user,
)

from database import supabase


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="GreenSwap | Sustainable Marketplace",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

def load_css():

    st.markdown(
        """
        <style>

        @import url(
        'https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap'
        );

        html, body, [class*="css"] {
            font-family: 'Poppins', sans-serif;
        }

        .stApp {
            background: linear-gradient(
                135deg,
                #F0F7F2,
                #E3F0E8,
                #FFF8F0
            );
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
            color: white !important;
        }

        h1, h2, h3 {
            color: #145A43 !important;
            font-weight: 700 !important;
        }

        .stTextInput input,
        .stTextArea textarea {
            background: white !important;
            color: #263B33 !important;
            border: 1.5px solid #B5D2BF !important;
            border-radius: 10px !important;
        }

        .stButton button,
        .stFormSubmitButton button {
            background: linear-gradient(
                90deg,
                #279B68,
                #176B4A
            ) !important;

            color: white !important;
            border: 0 !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }

        div[data-testid="stMetric"] {
            background: white;
            padding: 18px;
            border-radius: 14px;
            border: 1px solid #E2EBDF;
        }

        .hero {
            background: linear-gradient(
                120deg,
                #16452F,
                #31865A
            );

            padding: 38px;
            border-radius: 20px;
            color: white;
            margin-bottom: 24px;
        }

        .hero h1 {
            color: white !important;
        }

        .hero p {
            color: #E5F4E9 !important;
            line-height: 1.7;
        }

        .feature-card {
            background: white;
            padding: 22px;
            border-radius: 15px;
            border: 1px solid #E4ECE1;
            min-height: 160px;
        }

        .feature-card p {
            color: #68796D;
            font-size: 14px;
        }

        .footer {
            text-align: center;
            color: #52745C;
            font-size: 13px;
            margin-top: 35px;
            padding: 20px;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# HEADER
# --------------------------------------------------

def render_header():

    st.markdown(
        """
        <div class="hero" style="text-align:center;">

            <h1 style="font-size:42px;">
                ♻️ GreenSwap
            </h1>

            <p style="font-size:18px;">
                Give unused products a second life.<br>
                Make the planet greener. 🌿
            </p>

        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# LOGIN AND REGISTRATION
# --------------------------------------------------

def login_view():

    render_header()

    _, center, _ = st.columns([1, 1.5, 1])

    with center:

        st.subheader("Welcome to GreenSwap")

        login_tab, register_tab = st.tabs(
            ["🔐 Login", "✨ Create account"]
        )

        # LOGIN

        with login_tab:

            with st.form("login_form"):

                login_email = st.text_input(
                    "Email address",
                    key="login_email"
                )

                login_password = st.text_input(
                    "Password",
                    type="password",
                    key="login_password"
                )

                login_submitted = st.form_submit_button(
                    "Login to GreenSwap",
                    use_container_width=True
                )

            if login_submitted:

                try:

                    user = login_user(
                        login_email,
                        login_password
                    )

                    if user:

                        st.success(
                            f"Welcome back, {user.get('name', 'User')}!"
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Login failed. Check your email, password, "
                            "email confirmation and account status."
                        )

                except Exception as error:

                    st.error(f"Login error: {error}")

        # REGISTRATION

        with register_tab:

            with st.form("register_form"):

                name = st.text_input(
                    "Full name",
                    key="register_name"
                )

                email = st.text_input(
                    "Email address",
                    key="register_email"
                )

                phone = st.text_input(
                    "Phone number (optional)",
                    key="register_phone"
                )

                password = st.text_input(
                    "Create password",
                    type="password",
                    key="register_password"
                )

                confirm = st.text_input(
                    "Confirm password",
                    type="password",
                    key="confirm_password"
                )

                register_submitted = st.form_submit_button(
                    "Create account",
                    use_container_width=True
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
                            phone
                        )

                        if result["requires_email_confirmation"]:

                            st.success(
                                "Account created! Check your email "
                                "and confirm your address before logging in."
                            )

                        else:

                            st.success(
                                "Account created successfully!"
                            )

                            st.rerun()

                    except Exception as error:

                        st.error(
                            f"Registration error: {error}"
                        )

    st.markdown(
        '<div class="footer">'
        'GreenSwap · Reuse • Share • Reduce Waste'
        '</div>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# NOTIFICATIONS
# --------------------------------------------------

def show_notifications(user):

    st.subheader("Recent notifications")

    try:

        response = (
            supabase.table("notifications")
            .select("id,title,message,created_at,is_read")
            .eq("user_id", user["id"])
            .order("created_at", desc=True)
            .limit(10)
            .execute()
        )

        notifications = response.data or []

    except Exception as error:

        st.error(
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
                notification["created_at"]
            )

            if not notification["is_read"]:

                if st.button(
                    "Mark as read",
                    key=f"read_notification_{notification['id']}"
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


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

def dashboard(user):

    st.markdown(
        """
        <div class="hero">

            <h1>
                Give Things a Second Life.
            </h1>

            <p>
                Discover, exchange, sell and donate unused products.<br>
                Together, let's build a cleaner and greener planet.
            </p>

        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write(
        f"Welcome to GreenSwap, {user['name']}!"
    )

    st.subheader("Your GreenSwap overview")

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
                date.today().isoformat()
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
            "Available products",
            product_count
        )

        col2.metric(
            "Available food offers",
            food_count
        )

        col3.metric(
            "Requests sent",
            request_count
        )

    except Exception as error:

        st.error(
            f"Could not load dashboard statistics: {error}"
        )

    # Notifications

    show_notifications(user)

    # EXPLORE GREENSWAP

    st.subheader("Explore GreenSwap")

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown(
            """
            <div class="feature-card">

                <h3>🛍️ Marketplace</h3>

                <p>
                    Discover useful products,
                    exchange items and find
                    affordable options.
                </p>

            </div>
            """,
            unsafe_allow_html=True
        )

        st.button(
            "Explore marketplace",
            use_container_width=True,
            on_click=navigate_to,
            args=("Marketplace",),
            key="dashboard_marketplace"
        )

    with c2:

        st.markdown(
            """
            <div class="feature-card">

                <h3>🍱 Food sharing</h3>

                <p>
                    Share surplus food and
                    help reduce avoidable
                    food waste.
                </p>

            </div>
            """,
            unsafe_allow_html=True
        )

        st.button(
            "Explore food sharing",
            use_container_width=True,
            on_click=navigate_to,
            args=("Food donations",),
            key="dashboard_food"
        )

    with c3:

        st.markdown(
            """
            <div class="feature-card">

                <h3>🌎 Community impact</h3>

                <p>
                    Track completed exchanges
                    and items shared or received.
                </p>

            </div>
            """,
            unsafe_allow_html=True
        )

        st.button(
            "View impact",
            use_container_width=True,
            on_click=navigate_to,
            args=("Impact",),
            key="dashboard_impact"
        )

    st.markdown(
        """
        <div class="footer">
            ♻️ GreenSwap · Reuse • Share • Reduce Waste
            · Made for a greener tomorrow 🌍
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# NAVIGATION CALLBACK
# --------------------------------------------------

def navigate_to(page_name):

    st.session_state["nav_page"] = page_name


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

def main():

    load_css()

    try:

        user = current_user()

    except Exception as error:

        st.error(
            f"Could not verify your GreenSwap session: {error}"
        )

        user = None

    # LOGIN PAGE

    if not user:

        with st.sidebar:

            st.markdown(
                """
                <div style='text-align:center;padding:16px 0;'>

                    <div style='font-size:42px;'>
                        ♻️
                    </div>

                    <h2>GreenSwap</h2>

                    <p>Sustainable Living Platform</p>

                </div>
                """,
                unsafe_allow_html=True,
            )

            st.divider()

            st.info(
                "Log in to access the marketplace, food sharing, "
                "requests and admin tools."
            )

        login_view()

        return

    # AVAILABLE PAGES

    pages = [
        "Dashboard",
        "Marketplace",
        "Food donations",
        "My requests",
        "My listings",
        "Impact"
    ]

    if user.get("role") == "admin":

        pages.append("Admin")

    if st.session_state.get("nav_page") not in pages:

        st.session_state["nav_page"] = "Dashboard"

    # SIDEBAR

    with st.sidebar:

        st.markdown(
            """
            <div style='text-align:center;padding:16px 0;'>

                <div style='font-size:42px;'>
                    ♻️
                </div>

                <h2>GreenSwap</h2>

                <p>Sustainable Living Platform</p>

            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        st.write(
            f"👤 Welcome, **{user['name']}**"
        )

        page = st.radio(
            "Navigation",
            pages,
            key="nav_page",
            label_visibility="collapsed"
        )

        st.divider()

        st.caption(
            "Small actions create a greener world."
        )

        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):

            logout_user()

            st.rerun()

    # PAGE ROUTING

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

        from app_pages.admin import show

        show(user)


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    main()
