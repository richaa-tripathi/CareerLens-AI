import streamlit as st
import hashlib
import secrets
import sys
import re
import sqlite3
import logging
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database import get_connection

logger = logging.getLogger(__name__)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Create Account - CareerLens AI",
    page_icon="🎯",
    layout="centered"
)


# =====================================================
# DREAMY INDIGO PROFESSIONAL THEME
# =====================================================

st.markdown("""
<style>

/* MAIN BACKGROUND */

.stApp {
    background:
        radial-gradient(
            circle at 10% 10%,
            rgba(169, 154, 224, 0.22),
            transparent 35%
        ),
        radial-gradient(
            circle at 90% 85%,
            rgba(126, 159, 218, 0.20),
            transparent 35%
        ),
        linear-gradient(
            135deg,
            #E0DEF2,
            #EAE5F5,
            #DCDCF1
        );
}

/* PAGE CONTAINER */

.block-container {
    max-width: 680px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* BRAND HEADER */

.brand-card {
    background: linear-gradient(
        115deg,
        #777BD0,
        #9692DF,
        #B18BCF
    );
    padding: 30px 24px;
    border-radius: 23px;
    text-align: center;
    color: white;
    margin-bottom: 22px;
    box-shadow: 0 9px 25px rgba(90, 80, 160, 0.18);
    position: relative;
    overflow: hidden;
}

.brand-card h1 {
    color: white !important;
    font-size: 34px;
    font-weight: 850;
    margin: 0 0 8px 0;
}

.brand-card p {
    color: #F5F2FF !important;
    font-size: 14px;
    margin: 0;
}

.brand-icon {
    font-size: 39px;
    margin-bottom: 9px;
}

/* INTRODUCTION */

.intro-card {
    text-align: center;
    padding: 10px 5px 19px 5px;
}

.intro-card h2 {
    color: #454276 !important;
    font-size: 27px;
    font-weight: 800;
    margin-bottom: 8px;
}

.intro-card p {
    color: #77749A !important;
    font-size: 14px;
    line-height: 1.7;
    margin-bottom: 0;
}

/* REGISTRATION FORM CARD */

div[data-testid="stForm"] {
    background: rgba(255, 255, 255, 0.76);
    border: 1px solid rgba(255, 255, 255, 0.95);
    border-radius: 22px;
    padding: 25px;
    box-shadow: 0 8px 25px rgba(85, 75, 145, 0.09);
}

/* SECTION TITLES */

.section-title {
    color: #454276;
    font-size: 19px;
    font-weight: 800;
    margin-bottom: 5px;
}

.section-caption {
    color: #8581A4;
    font-size: 13px;
    margin-bottom: 15px;
}

/* INPUT LABELS */

div[data-testid="stTextInput"] label {
    color: #454276 !important;
    font-weight: 650 !important;
    font-size: 13px;
}

/* INPUT FIELDS */

div[data-testid="stTextInput"] input {
    border-radius: 11px !important;
    border: 1px solid #D8D4EE !important;
    background: rgba(255,255,255,0.92) !important;
    min-height: 46px;
    color: #454276 !important;
    transition: all 0.2s ease;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #8588D9 !important;
    box-shadow: 0 0 0 3px rgba(133,136,217,0.12) !important;
}

/* FORM BUTTON */

div[data-testid="stFormSubmitButton"] button {
    border-radius: 12px !important;
    background: linear-gradient(
        110deg,
        #777BD0,
        #9B87D7
    ) !important;
    color: white !important;
    border: none !important;
    font-weight: 750 !important;
    font-size: 15px;
    min-height: 49px;
    transition: all 0.2s ease;
    box-shadow: 0 5px 13px rgba(105,100,190,0.13);
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: linear-gradient(
        110deg,
        #686CC2,
        #8975C8
    ) !important;
    box-shadow: 0 6px 16px rgba(105,100,190,0.22);
    transform: translateY(-1px);
}

/* LOGIN CARD */

.login-card {
    background: rgba(255, 255, 255, 0.58);
    border: 1px solid rgba(255, 255, 255, 0.9);
    border-radius: 17px;
    padding: 19px;
    text-align: center;
    margin-top: 23px;
    box-shadow: 0 5px 17px rgba(80,75,140,0.06);
}

.login-card h3 {
    color: #4F528E !important;
    font-size: 17px;
    font-weight: 800;
    margin-bottom: 6px;
}

.login-card p {
    color: #77749A !important;
    font-size: 13px;
    margin-bottom: 0;
}

/* LOGIN PAGE LINK */

a[data-testid="stPageLink-NavLink"] {
    color: #6569BD;
    font-weight: 750;
    background: rgba(255,255,255,0.58);
    border: 1px solid rgba(133,136,217,0.22);
    border-radius: 12px;
    padding: 11px 15px;
    transition: all 0.2s ease;
}

a[data-testid="stPageLink-NavLink"]:hover {
    background: rgba(255,255,255,0.95);
    border-color: #999BE0;
    color: #5054A4;
}

/* FOOTER */

.footer-text {
    text-align: center;
    color: #8581A4;
    font-size: 11px;
    line-height: 1.8;
    margin-top: 24px;
    padding-bottom: 8px;
}

/* DIVIDER */

div[data-testid="stForm"] hr {
    border-color: #E3E0F1;
}

/* ALERTS */

div[data-testid="stAlert"] {
    border-radius: 12px;
}

/* MOBILE RESPONSIVE */

@media (max-width: 600px) {

    .block-container {
        padding: 1.2rem 1rem 2rem 1rem;
    }

    .brand-card {
        padding: 23px 17px;
        border-radius: 19px;
    }

    .brand-card h1 {
        font-size: 29px;
    }

    .brand-card p {
        font-size: 12px;
    }

    .brand-icon {
        font-size: 34px;
    }

    .intro-card h2 {
        font-size: 23px;
    }

    .intro-card p {
        font-size: 13px;
    }

    div[data-testid="stForm"] {
        padding: 18px 15px;
    }

    .section-title {
        font-size: 17px;
    }

    .login-card {
        padding: 16px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# BRAND HEADER
# =====================================================

st.html("""
<div class="brand-card">

    <div class="brand-icon">🎯</div>

    <h1>CareerLens AI</h1>

    <p>Your Personal AI-Powered Career Companion</p>

</div>
""")


# =====================================================
# PAGE INTRODUCTION
# =====================================================

st.html("""
<div class="intro-card">

    <h2>✨ Create Your Account</h2>

    <p>
        Start building your future with smarter career
        insights, personalized guidance and AI-powered tools.
    </p>

</div>
""")


# =====================================================
# REGISTRATION FORM
# =====================================================

with st.form("registration_form"):

    st.html("""
    <div class="section-title">
        👤 Personal Details
    </div>

    <div class="section-caption">
        Tell us a little about yourself.
    </div>
    """)

    name = st.text_input(
        "Full Name",
        placeholder="Enter your full name",
        max_chars=80
    )

    email = st.text_input(
        "Email Address",
        placeholder="example@email.com",
        max_chars=254
    )

    st.write("")
    st.divider()

    st.html("""
    <div class="section-title">
        🔐 Account Security
    </div>

    <div class="section-caption">
        Create a strong password to protect your account.
    </div>
    """)

    password = st.text_input(
        "Create Password",
        type="password",
        placeholder="Minimum 8 characters",
        max_chars=128
    )

    confirm_password = st.text_input(
        "Confirm Password",
        type="password",
        placeholder="Re-enter your password",
        max_chars=128
    )

    st.write("")

    submitted = st.form_submit_button(
        "✨ Create My Account",
        type="primary",
        use_container_width=True
    )


# =====================================================
# INPUT VALIDATION
# =====================================================

def validate_registration(
    name,
    email,
    password,
    confirm_password
):

    clean_name = name.strip()
    clean_email = email.strip().lower()

    if (
        not clean_name
        or not clean_email
        or not password
        or not confirm_password
    ):

        return None, "Please fill in all fields."

    if len(clean_name) < 2:

        return None, "Name must contain at least 2 characters."

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        clean_email
    ):

        return None, "Please enter a valid email address."

    if len(password) < 8:

        return None, "Password must contain at least 8 characters."

    if password != confirm_password:

        return None, "Passwords do not match."

    return {
        "name": clean_name,
        "email": clean_email
    }, None


# =====================================================
# PASSWORD HASHING
# =====================================================

def hash_password(password):

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
    )

    return salt.hex() + ":" + password_hash.hex()


# =====================================================
# REGISTRATION LOGIC
# =====================================================

if submitted:

    validated_data, validation_error = validate_registration(
        name,
        email,
        password,
        confirm_password
    )

    if validation_error:

        st.error(validation_error)

    else:

        stored_hash = hash_password(password)

        conn = None

        try:

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (
                    validated_data["name"],
                    validated_data["email"],
                    stored_hash
                )
            )

            conn.commit()

            st.success(
                "Account created successfully! 🎉"
            )

            st.balloons()

            st.info(
                "Your account is ready. You can now log in."
            )

        except sqlite3.IntegrityError:

            if conn is not None:
                conn.rollback()

            st.error(
                "This email is already registered. "
                "Please use another email."
            )

        except Exception:

            if conn is not None:
                conn.rollback()

            logger.exception(
                "Account registration failed"
            )

            st.error(
                "Unable to create your account. Please try again."
            )

        finally:

            if conn is not None:
                conn.close()


# =====================================================
# LOGIN SECTION
# =====================================================

st.html("""
<div class="login-card">

    <h3>Already have an account?</h3>

    <p>
        Welcome back! Continue your career journey.
    </p>

</div>
""")


st.page_link(
    "pages/0_Login.py",
    label="🔑 Go to Login Page",
    use_container_width=True
)


# =====================================================
# FOOTER
# =====================================================

st.html("""
<div class="footer-text">

    CareerLens AI | Your Career, Your Journey 🚀

    <br>

    Discover • Analyze • Grow

</div>
""")