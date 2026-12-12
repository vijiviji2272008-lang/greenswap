import streamlit as st

from authentication import (
    current_user,
    login_user,
    register_user,

    logout_user
)

from database import supabase
from config import APP_NAME
from utils.helpers import render_header

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        135deg,
        #F0F7F2,
        #E3F0E8,
        #FDF7F0
    );
    color: #263B33;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #123D32,
        #17634A
    );
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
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
    background-color: #FFFFFF !important;
    color: #263B33 !important;
    border: 1.5px solid #B5D2BF !important;
    border-radius: 10px !important;
    min-height: 45px;
}

/* Input focus */
.stTextInput input:focus,
.stTextArea textarea:focus {
    border: 2px solid #279B68 !important;
    box-shadow: 0 0 5px #279B6850;
}

/* Buttons */
.stButton button {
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
    transition: 0.3s ease;
}

/* Button hover */
.stButton button:hover {
    background: #145A43 !important;
    color: white !important;
    transform: translateY(-2px);
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
    color: #145A43 !important;
    font-weight: 600;
}

/* Selected tab */
.stTabs [aria-selected="true"] {
    color: #279B68 !important;
}

/* Form and bordered containers */
[data-testid="stForm"],
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.88);
    border-radius: 16px;
}

/* Success messages */
[data-testid="stAlert"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="GreenSwap | Sustainable Marketplace",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)




# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

def load_css():

    st.markdown("""
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }

    .stApp {
        background-color: #f5f8f3;
    }

    /* Sidebar */

    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #123d2a,
            #1d583b
        );
    }

    section[data-testid="stSidebar"] * {
        color: white !important;
    }

    section[data-testid="stSidebar"] button {
        border-radius: 10px;
    }

    /* Main headings */

    h1, h2, h3 {
        color: #16452f;
        font-weight: 700;
    }

    /* Buttons */

    .stButton > button {
        background: #237a4b;
        color: white;
        border: none;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: 600;
        transition: 0.3s;
    }

    .stButton > button:hover {
        background: #145c36;
        color: white;
        border: none;
    }

    /* Hero section */

    .hero {
        background: linear-gradient(
            120deg,
            #16452f,
            #31865a
        );

        padding: 55px 45px;
        border-radius: 22px;
        color: white;
        margin-bottom: 30px;
    }

    .hero h1 {
        color: white;
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 12px;
    }

    .hero p {
        color: #e5f4e9;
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
    }

    /* Metric cards */

    div[data-testid="stMetric"] {
        background: white;
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #e2ebdf;
        box-shadow: 0 3px 12px rgba(0,0,0,0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #52745c;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #1b7044;
        font-weight: 800;
    }

    /* Feature cards */

    .feature-card {
        background: white;
        padding: 25px;
        border-radius: 16px;
        border: 1px solid #e4ece1;
        min-height: 175px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.03);
    }

    .feature-card h3 {
        font-size: 19px;
        margin-bottom: 10px;
    }

    .feature-card p {
        color: #68796d;
        font-size: 14px;
        line-height: 1.7;
    }

    .feature-icon {
        font-size: 32px;
        margin-bottom: 12px;
    }

    /* Login card */

    .login-heading {
        text-align: center;
        padding: 20px;
    }

    .login-heading h1 {
        font-size: 40px;
    }

    /* Footer */

    .footer {
        text-align: center;
        padding: 30px;
        color: #6c806f;
        font-size: 13px;
        margin-top: 40px;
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


# --------------------------------------------------
# LOGIN AND REGISTRATION
# --------------------------------------------------

def login_view():

    st.markdown("""
    <div class="login-heading">

    st.markdown("""
<div style="text-align:center; padding:25px;">

    <h1 style="
        color:#145A43;
        font-size:42px;
        font-weight:800;
        margin-bottom:15px;">
        ♻️ GreenSwap
    </h1>

    <p style="
        color:#496B59;
        font-size:19px;
        line-height:1.7;">
        Give unused products a second life.<br>
        Make the planet greener. 🌿
    </p>

</div>
""", unsafe_allow_html=True)    

    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.markdown("### Welcome to GreenSwap")

        tab1, tab2 = st.tabs([
            "🔐 Login",
            "✨ Create Account"
        ])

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
                        "Account created! Please check your email and confirm your email address before logging in."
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


# --------------------------------------------------
# USER AUTHENTICATION
# --------------------------------------------------

user = current_user()

if not user:

    login_view()

    st.stop()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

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


with st.sidebar:

    st.markdown("""
    <div style="text-align:center; padding:20px 0;">

        <div style="font-size:45px;">♻️</div>

        <h2 style="color:white;">
            GreenSwap
        </h2>

        <p style="color:#d5eadb;">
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


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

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

    # DASHBOARD STATISTICS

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

        st.error(f"Could not load dashboard statistics: {exc}")



# --------------------------------------------------
# OTHER APPLICATION PAGES
# --------------------------------------------------

elif page == "Marketplace":

    from pages.marketplace import show
    show(user)


elif page == "Food donations":

    from pages.food_donation import show
    show(user)


elif page == "My requests":

    from pages.requests_page import show
    show(user)


elif page == "My listings":

    from pages.my_listings import show
    show(user)


elif page == "Impact":

    from pages.impact import show
    show(user)


elif page == "Admin":

    from pages.admin import show
    show(user)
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


# --------------------------------------------------
# OTHER APPLICATION PAGES
# --------------------------------------------------

elif page == "Marketplace":

    from pages.marketplace import show

    show(user)


elif page == "Food donations":

    from pages.food_donation import show

    show(user)


elif page == "My requests":

    from pages.requests_page import show

    show(user)


elif page == "My listings":

    from pages.my_listings import show

    show(user)


elif page == "Impact":

    from pages.impact import show

    show(user)


elif page == "Admin":

    from pages.admin import show

    show(user)
