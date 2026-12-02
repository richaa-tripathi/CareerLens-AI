import streamlit as st
import hashlib
import hmac
import json
import logging
import sys
from pathlib import Path

# =====================================================
# PROJECT PATH
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =====================================================
# IMPORTS
# =====================================================

from database import get_connection
from auth import (
    get_cookie_manager,
    restore_login,
    start_login_session
)

logger = logging.getLogger(__name__)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

# Page configuration is handled by app.py.
# Do not call st.set_page_config() again here.


# =====================================================
# PASSWORD VERIFICATION
# =====================================================

def verify_password(password, stored_value):
    """
    Supports common PBKDF2 storage formats:
    JSON, salt:hash, salt$hash and concatenated hex.
    """

    if not stored_value:
        return False

    try:
        if isinstance(stored_value, bytes):
            stored_value = stored_value.decode("utf-8")

        stored_value = str(stored_value)

        salt = None
        expected_hash = None

        # Format 1: JSON containing salt and hash
        try:
            data = json.loads(stored_value)

            if isinstance(data, dict):
                salt = data.get("salt")
                expected_hash = (
                    data.get("hash")
                    or data.get("password_hash")
                )
        except (ValueError, TypeError):
            pass

        # Format 2: salt:hash or salt$hash
        if salt is None:
            for separator in [":", "$"]:
                if separator in stored_value:
                    parts = stored_value.split(separator, 1)

                    if len(parts) == 2:
                        salt, expected_hash = parts
                        break

        # Format 3: 32-character salt + 64-character hash
        if salt is None and len(stored_value) == 96:
            salt = stored_value[:32]
            expected_hash = stored_value[32:]

        if not salt or not expected_hash:
            return False

        # Decode hexadecimal salt where possible
        try:
            salt_bytes = bytes.fromhex(str(salt))
        except ValueError:
            salt_bytes = str(salt).encode("utf-8")

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt_bytes,
            200000
        )

        calculated_hex = calculated_hash.hex()

        return hmac.compare_digest(
            calculated_hex,
            str(expected_hash).lower()
        )

    except Exception:
        logger.exception("Password verification failed.")
        return False


# =====================================================
# DATABASE USER LOOKUP
# =====================================================

def get_user_by_email(email):

    conn = None

    try:
        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, name, email, password_hash
            FROM users
            WHERE LOWER(email) = LOWER(?)
            LIMIT 1
            """,
            (email.strip(),)
        )

        return cursor.fetchone()

    except Exception:
        logger.exception("User lookup failed.")
        return None

    finally:
        if conn:
            conn.close()


# =====================================================
# COOKIE MANAGER
# =====================================================

try:
    cookie_manager = get_cookie_manager()

except Exception:
    logger.exception("Cookie manager initialization failed.")

    st.error(
        "Unable to initialize login session. "
        "Please restart the application."
    )

    st.stop()


# =====================================================
# RESTORE EXISTING LOGIN
# =====================================================

try:
    if restore_login(cookie_manager):

        st.switch_page("pages/1_Dashboard.py")
        st.stop()

except Exception:
    logger.exception("Login restoration failed.")

    st.error(
        "Unable to restore your saved login session. "
        "Please refresh the page."
    )

    st.stop()


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown(
    """
    <style>

    .stApp {
        background:
            linear-gradient(
                135deg,
                #F3F2FC 0%,
                #EAE8F8 50%,
                #F5F0FA 100%
            );
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 850px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .login-heading {
        text-align: center;
        color: #393B78;
        font-size: 38px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .login-subheading {
        text-align: center;
        color: #7778A9;
        font-size: 15px;
        margin-bottom: 28px;
    }

    .login-card {
        background: rgba(255,255,255,0.78);
        border: 1px solid #E0DDF3;
        border-radius: 22px;
        padding: 30px;
        box-shadow: 0 10px 35px rgba(85,83,160,0.09);
    }

    .login-welcome {
        color: #393B78;
        font-size: 25px;
        font-weight: 750;
        margin-bottom: 7px;
    }

    .login-description {
        color: #7778A9;
        font-size: 14px;
        margin-bottom: 22px;
    }

    div[data-testid="stTextInput"] label {
        color: #393B78;
        font-weight: 600;
    }

    div[data-testid="stTextInput"] input {
        border-radius: 10px;
        border: 1px solid #DCD8EF;
        background: rgba(255,255,255,0.9);
    }

    div[data-testid="stButton"] button {
        border-radius: 11px;
        border: none;
        min-height: 45px;
        font-weight: 650;
        background: linear-gradient(
            110deg,
            #686FC5 0%,
            #8588D9 55%,
            #B99AD8 100%
        );
        color: white;
    }

    div[data-testid="stButton"] button:hover {
        background: linear-gradient(
            110deg,
            #5B62B5 0%,
            #777BCF 55%,
            #A98BCB 100%
        );
        color: white;
        border: none;
    }

    .login-footer {
        text-align: center;
        color: #8583AA;
        font-size: 12px;
        margin-top: 25px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# LOGIN HEADER
# =====================================================

st.markdown(
    '<div class="login-heading">CareerLens AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="login-subheading">'
    'Your Personal AI-Powered Career Companion'
    '</div>',
    unsafe_allow_html=True
)


# =====================================================
# LOGIN CARD
# =====================================================

left, center, right = st.columns([1, 1.35, 1])

with center:

    st.markdown(
        """
        <div class="login-card">
            <div class="login-welcome">
                Welcome Back!
            </div>
            <div class="login-description">
                Login to continue your career journey.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("careerlens_login_form"):

        email = st.text_input(
            "Email Address",
            placeholder="Enter your registered email",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            placeholder="Enter your password",
            type="password",
            key="login_password"
        )

        login_button = st.form_submit_button(
            "🔐 Login to CareerLens AI",
            use_container_width=True
        )

    # =================================================
    # LOGIN PROCESS
    # =================================================

    if login_button:

        email = email.strip()

        if not email or not password:

            st.warning(
                "Please enter both email address and password."
            )

        else:

            with st.spinner("Verifying your login details..."):

                user = get_user_by_email(email)

                if user is None:

                    st.error(
                        "No account found with this email address."
                    )

                else:

                    password_valid = verify_password(
                        password,
                        user["password_hash"]
                    )

                    if not password_valid:

                        st.error(
                            "Incorrect password. Please try again."
                        )

                    else:

                        try:

                            start_login_session(
                                user["id"],
                                cookie_manager
                            )

                            st.session_state["logged_in"] = True
                            st.session_state["user_id"] = user["id"]
                            st.session_state["user_name"] = user["name"]
                            st.session_state["user_email"] = user["email"]

                            st.session_state.pop(
                                "login_pending",
                                None
                            )

                            st.success("Login successful!")

                            st.switch_page(
                                "pages/1_Dashboard.py"
                            )

                            st.stop()

                        except Exception:

                            logger.exception(
                                "Unable to create login session."
                            )

                            st.error(
                                "Login could not be completed. "
                                "Please try again."
                            )


# =====================================================
# CREATE ACCOUNT NAVIGATION
# =====================================================

with center:

    st.markdown(
        "<div style='text-align:center; margin-top:22px; "
        "color:#7778A9;'>"
        "Don't have an account?"
        "</div>",
        unsafe_allow_html=True
    )

    if st.button(
        "📝 Create New Account",
        use_container_width=True,
        key="login_create_account_button"
    ):

        st.switch_page(
            "pages/2_Create_Account.py"
        )


# =====================================================
# FOOTER
# =====================================================

st.markdown(
    """
    <div class="login-footer">
        CareerLens AI · Smart Career Decisions with AI
    </div>
    """,
    unsafe_allow_html=True
)