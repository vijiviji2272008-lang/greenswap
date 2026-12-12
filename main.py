import streamlit as st

from authentication import (
    current_user,
    login_user,
    register_user,
    logout_user
)

from database import supabase


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="GreenSwap | Sustainable Marketplace",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# CUSTOM CSS - PREMIUM ECO THEME
# ==================================================

def load_css():

    st.markdown("""
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }

    /* Main background */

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

    /* Sidebar */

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

    /* Headings */

    h1, h2, h3 {
        color: #145A43 !important;
        font-weight: 750 !important;
    }

    /* Normal text */

    p, label, li {
        color: #263B33;
    }

    /* Input fields */

    .stTextInput input,
    .stTextArea textarea {
        background-color: white !important;
        color: #263B33 !important;
        border: 1.5px solid #B5D2BF !important;
        border-radius: 10px !important;
        min-height: 45px;
    }

    /* Input focus */

    .stTextInput input:focus,
    .stTextArea textarea:focus {
        border: 2px solid #279B68 !important;
    }

    /* Buttons */

    .stButton button,
    .stFormSubmitButton button {
        background: linear-gradient(
            90deg,
            #279B68,
            #176B4A
        ) !important;

        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 20px !important;
        font-weight: 650 !important;
    }

    .stButton button:hover,
    .stFormSubmitButton button:hover {
        background: #145A43 !important;
        color: white !important;
    }

    /* Tabs */

    .stTabs [data-baseweb="tab"] {
        color: #145A43 !important;
        font-weight: 600;
    }

    .stTabs [aria-selected="true"] {
        color: #279B68 !important;
    }

    /* Hero section */

    .hero {
        background: linear-gradient(
            120deg,
            #16452F,
            #31865A
        );

        padding: 45px;
        border-radius: 22px;
        color: white;
        margin-bottom: 30px;
        box-shadow: 0 8px 25px rgba(20,80,50,0.12);
    }

    .hero h1 {
        color: white !important;
        font-size: 38px;
        font-weight: 800;
    }

    .hero p {
        color: #E5F4E9 !important;
        font-size: 16px;
        line-height: 1.8;
    }

    .hero-tag {
        background: rgba(255,255,255,0.18);
        padding: 8px 15px;
        border-radius: 30px;
        display: inline-block;
        font-size: 13px;
        margin-bottom: 15px;
        color: white;
    }

    /* Metric cards */

    div[data-testid="stMetric"] {
        background: white;
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #E2EBDF;
        box-shadow: 0 3px 12px rgba(0,0,0,0.04);
    }

    /* Feature cards */

    .feature-card {
        background: white;
        padding: 25px;
        border-radius: 16px;
        border: 1px solid #E4ECE1;
        min-height: 175px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.04);
    }

    .feature-card h3 {
        font-size: 19px;
        margin-bottom: 10px;
    }

    .feature-card p {
        color: #68796D !important;
        font-size: 14px;
        line-height: 1.7;
    }

    .feature-icon {
        font-size: 32px;
        margin-bottom: 12px;
    }

    /* Footer */

    .footer {
        text-align: center;
        padding: 30px;
        color: #52745C;
        font-size: 13px;
        margin-top: 40px;
    }

    /* Containers */

    [data-testid="stForm"],
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px;
    }

    /* Hide Streamlit decoration */

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    </style>
    """, unsafe_allow_html=True)


load_css()


# ==================================================
# GREEN SWAP HEADER
# ==================================================


def render_green_header():

    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #16452F, #31865A);
            padding: 40px;
            border-radius: 22px;
            text-align: center;
            margin-bottom: 30px;
        ">

            <h1 style="
                color: white;
                font-size: 45px;
                font-weight: 800;
                margin-bottom: 15px;
            ">
                ♻️ GreenSwap
            </h1>

            <p style="
                color: #FFFFFF;
                font-size: 19px;
                line-height: 1.8;
            ">
                Give unused products a second life.<br>
                Make the planet greener. 🌿
            </p>

        </div>
        """,
        unsafe_allow_html=True
    )

# ==================================================
# LOGIN AND REGISTRATION
# ==================================================

def login_view():

    render_green_header()

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.markdown("### Welcome to GreenSwap")

        tab1, tab2 = st.tabs([
            "🔐 Login",
            "✨ Create Account"
        ])

        # LOGIN

        with tab1:

            with st.form("login_form"):

                email = st.text_input(
                    "Email address"
                ).strip().lower()

                password = st.text_input(
                    "Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Login to GreenSwap",
                    use_container_width=True
                )

            if submitted:

                user = login_user(email, password)

                if user:

                    st.success("Welcome back!")

                    st.rerun()

                else:

                    st.error(
                        "Invalid email/password or inactive account."
                    )

        # REGISTRATION

        with tab2:

            with st.form("register_form"):

                name = st.text_input("Full Name")

                email = st.text_input("Email Address")

                phone = st.text_input(
                    "Phone Number (Optional)"
                )

                password = st.text_input(
                    "Create Password",
                    type="password"
                )

                confirm = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

            if submitted:

                try:

                    if password != confirm:

                        raise ValueError(
                            "Passwords do not match."
                        )

                    register_user(
                        name,
                        email,
                        password,
                        phone
                    )

                    st.success(
                        "Account created! Please check your email "
                        "and confirm your email address before logging in."
                    )

                except ValueError as exc:

                    st.error(str(exc))

    st.markdown("""
    <div class="footer">
        ♻️ GreenSwap | Reuse • Share • Reduce Waste
        <br><br>
        Together for a sustainable future 🌱
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# USER AUTHENTICATION
# ==================================================

user = current_user()

if not user:

    login_view()

    st.stop()


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

pages = [
    "Dashboard",
    "Marketplace",
    "Food donations",
    "My requests",
    "My listings",
    "Impact"
]

if user["role"] == "admin":

    pages.append("Admin")


if "nav_page" not in st.session_state:

    st.session_state["nav_page"] = "Dashboard"


# Handle users whose previous page is no longer available.

if st.session_state["nav_page"] not in pages:

    st.session_state["nav_page"] = "Dashboard"


with st.sidebar:

    st.markdown("""
    <div style="text-align:center;padding:20px 0;">

        <div style="font-size:45px;">♻️</div>

        <h2 style="color:white;">
            GreenSwap
        </h2>

        <p style="color:#D5EADB;">
            Sustainable Living Platform
        </p>

    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.write(f"👤 Welcome, **{user['name']}**")

    st.caption("MAIN MENU")

    page = st.radio(
        "Navigation",
        pages,
        key="nav_page",
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        "🌱 **Small actions create a greener world.**"
    )

    if st.button(
        "🚪 Logout",
        use_container_width=True
    ):

        logout_user()

        st.rerun()


# ==================================================
# DASHBOARD
# ==================================================

if page == "Dashboard":

    st.markdown("""
    <div class="hero">

        <div class="hero-tag">
            🌍 SUSTAINABLE LIVING STARTS HERE
        </div>

        <h1>Give Things a Second Life.</h1>

        <p>
            Welcome to GreenSwap! Discover, exchange,
            sell and donate unused products.
            <br>
            Together, let's build a cleaner and greener planet.
        </p>

    </div>
    """, unsafe_allow_html=True)

    # STATISTICS

    st.markdown("## 📊 Your GreenSwap Overview")

    c1, c2, c3 = st.columns(3)

    try:

        products = (
            supabase.table("listings")
            .select("*", count="exact", head=True)
            .eq("status", "available")
            .execute()
        )

        food = (
            supabase.table("food_listings")
            .select("*", count="exact", head=True)
            .eq("status", "available")
            .execute()
        )

        requests = (
            supabase.table("requests")
            .select("*", count="exact", head=True)
            .eq("requester_id", user["id"])
            .execute()
        )

        c1.metric(
            "Available Products",
            products.count or 0,
            "Ready to reuse"
        )

        c2.metric(
            "Food Donations",
            food.count or 0,
            "Available food posts"
        )

        c3.metric(
            "My Requests",
            requests.count or 0,
            "Your activities"
        )

    except Exception as exc:

        st.error(
            f"Could not load dashboard statistics: {exc}"
        )

    # QUICK ACCESS

    st.markdown("## 🌿 Explore GreenSwap")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("""
        <div class="feature-card">

            <div class="feature-icon">🛍️</div>

            <h3>Marketplace</h3>

            <p>
                Discover useful products,
                exchange items and find
                affordable options.
            </p>

        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Explore Marketplace",
            key="marketplace_btn",
            use_container_width=True
        ):

            st.session_state["nav_page"] = "Marketplace"

            st.rerun()

    with col2:

        st.markdown("""
        <div class="feature-card">

            <div class="feature-icon">🍱</div>

            <h3>Food Donations</h3>

            <p>
                Share surplus food and help
                people in need instead of
                wasting valuable food.
            </p>

        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Explore Food Donations",
            key="food_btn",
            use_container_width=True
        ):

            st.session_state["nav_page"] = "Food donations"

            st.rerun()

    with col3:

        st.markdown("""
        <div class="feature-card">

            <div class="feature-icon">🌎</div>

            <h3>Environmental Impact</h3>

            <p>
                Explore how reuse, sharing
                and donations contribute
                to sustainability.
            </p>

        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "View Impact",
            key="impact_btn",
            use_container_width=True
        ):

            st.session_state["nav_page"] = "Impact"

            st.rerun()

    # BOTTOM SECTION

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="hero">

        <h1 style="font-size:30px;">
            Every Item Deserves a Second Chance 🌱
        </h1>

        <p>
            Don't throw away what someone else could use.
            Share resources, reduce waste and create
            a sustainable community with GreenSwap.
        </p>

    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="footer">

        ♻️ GreenSwap

        <br>

        Reuse • Share • Reduce Waste

        <br><br>

        Made for a greener tomorrow 🌍

    </div>
    """, unsafe_allow_html=True)


# ==================================================
# MARKETPLACE
# ==================================================

elif page == "Marketplace":

    from pages.marketplace import show

    show(user)


# ==================================================
# FOOD DONATIONS
# ==================================================

elif page == "Food donations":

    from pages.food_donation import show

    show(user)


# ==================================================
# MY REQUESTS
# ==================================================

elif page == "My requests":

    from pages.requests_page import show

    show(user)


# ==================================================
# MY LISTINGS
# ==================================================

elif page == "My listings":

    from pages.my_listings import show

    show(user)


# ==================================================
# IMPACT
# ==================================================

elif page == "Impact":

    from pages.impact import show

    show(user)


# ==================================================
# ADMIN
# ==================================================

elif page == "Admin":

    if user["role"] == "admin":

        from pages.admin import show

        show(user)

    else:

        st.error("Access denied.")
