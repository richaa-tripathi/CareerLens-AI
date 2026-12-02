import streamlit as st
import sys
import hashlib
import hmac
import secrets
import sqlite3
import logging
import re

from pathlib import Path
from html import escape

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from auth import get_cookie_manager, restore_login, logout_user
from database import get_connection
from navigation import show_dashboard_button


# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Profile Settings - CareerLens AI",
    page_icon="👤",
    layout="wide"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PASSWORD_ITERATIONS = 200000
PASSWORD_SALT_LENGTH = 16


# =====================================================
# AUTHENTICATION
# =====================================================

cookie_manager = get_cookie_manager()

if not restore_login(cookie_manager):
    st.switch_page("pages/0_Login.py")
    st.stop()

user_id = st.session_state.get("user_id")

if not user_id:
    st.switch_page("pages/0_Login.py")
    st.stop()


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def validate_email(email):

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, email))


def hash_password(password):

    salt = secrets.token_bytes(PASSWORD_SALT_LENGTH)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS
    )

    return salt.hex() + ":" + password_hash.hex()


def verify_password(password, stored_hash):

    try:
        salt_hex, saved_hash = stored_hash.split(":", 1)

        salt = bytes.fromhex(salt_hex)

        if len(salt) != PASSWORD_SALT_LENGTH:
            return False

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            PASSWORD_ITERATIONS
        ).hex()

        return hmac.compare_digest(
            calculated_hash,
            saved_hash
        )

    except (ValueError, TypeError):
        return False


def get_user_details():

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, email, password_hash, created_at
            FROM users
            WHERE id = ?
        """, (user_id,))

        user = cursor.fetchone()

        return dict(user) if user else None

    except Exception:
        logger.exception("Unable to retrieve user details")
        return None

    finally:
        if conn:
            conn.close()


def get_table_count(table_name):

    allowed_tables = {
        "resumes",
        "job_descriptions",
        "analysis_history",
        "job_applications"
    }

    if table_name not in allowed_tables:
        return 0

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            f"SELECT COUNT(*) FROM {table_name} WHERE user_id = ?",
            (user_id,)
        )

        result = cursor.fetchone()

        return int(result[0]) if result else 0

    except Exception:
        logger.exception(
            "Unable to count records in %s",
            table_name
        )
        return 0

    finally:
        if conn:
            conn.close()


def update_profile(name, email):

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE users
            SET name = ?, email = ?
            WHERE id = ?
        """, (name, email, user_id))

        if cursor.rowcount == 0:
            conn.rollback()
            return False, "User account could not be found."

        conn.commit()

        return True, "Profile updated successfully!"

    except sqlite3.IntegrityError:

        if conn:
            conn.rollback()

        return False, "This email address is already registered."

    except Exception:

        if conn:
            conn.rollback()

        logger.exception("Profile update failed")

        return False, "Unable to update profile. Please try again."

    finally:
        if conn:
            conn.close()


def change_user_password(new_password):

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        new_password_hash = hash_password(new_password)

        cursor.execute("""
            UPDATE users
            SET password_hash = ?
            WHERE id = ?
        """, (new_password_hash, user_id))

        if cursor.rowcount == 0:
            conn.rollback()
            return False

        cursor.execute("""
            DELETE FROM user_sessions
            WHERE user_id = ?
        """, (user_id,))

        conn.commit()

        return True

    except Exception:

        if conn:
            conn.rollback()

        logger.exception("Password update failed")

        return False

    finally:
        if conn:
            conn.close()


# =====================================================
# FETCH USER DETAILS
# =====================================================

user = get_user_details()

if not user:
    st.error("User account could not be found.")
    st.stop()

account_id = user.get("id")
user_name = user.get("name") or ""
user_email = user.get("email") or ""
stored_password_hash = user.get("password_hash") or ""
created_at = user.get("created_at") or "Not available"


# =====================================================
# ACCOUNT STATISTICS
# =====================================================

resume_count = get_table_count("resumes")
job_count = get_table_count("job_descriptions")
analysis_count = get_table_count("analysis_history")
application_count = get_table_count("job_applications")


# =====================================================
# DREAMY INDIGO THEME
# =====================================================

st.markdown("""
<style>

/* PAGE BACKGROUND */

.stApp {
    background: linear-gradient(
        135deg,
        #E0DEF2 0%,
        #EAE8F7 50%,
        #F2E9F8 100%
    );
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* HERO HEADER */

.profile-header {
    background: linear-gradient(
        115deg,
        #626BC0 0%,
        #8588D9 52%,
        #B99AD8 100%
    );
    padding: 36px 34px;
    border-radius: 25px;
    margin-bottom: 28px;
    box-shadow: 0 12px 30px rgba(75,70,145,0.19);
    position: relative;
    overflow: hidden;
}

.profile-header h1 {
    color: #FFFFFF !important;
    font-size: 34px !important;
    font-weight: 800 !important;
    margin: 0 0 10px 0 !important;
}

.profile-header p {
    color: #F4F2FF !important;
    font-size: 15px !important;
    margin: 0 !important;
    line-height: 1.7;
}

.profile-tag {
    display: inline-block;
    background: rgba(255,255,255,0.18);
    border: 1px solid rgba(255,255,255,0.30);
    color: white;
    padding: 6px 14px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 15px;
}

/* SECTION HEADINGS */

.section-heading {
    color: #494B83;
    font-size: 22px;
    font-weight: 800;
    margin-top: 30px;
    margin-bottom: 17px;
    letter-spacing: -0.3px;
}

/* STATISTICS CARDS */

.metric-card {
    background: rgba(255,255,255,0.86);
    border: 1px solid rgba(255,255,255,0.98);
    border-radius: 19px;
    padding: 21px;
    min-height: 145px;
    width: 100%;
    box-sizing: border-box;
    box-shadow: 0 7px 22px rgba(85,75,145,0.08);
    display: flex;
    flex-direction: column;
    justify-content: center;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.metric-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 11px 25px rgba(85,75,145,0.13);
}

.metric-label {
    color: #7776A0;
    font-size: 13px;
    font-weight: 650;
    margin-bottom: 11px;
}

.metric-value {
    color: #454276;
    font-size: 32px;
    font-weight: 800;
    line-height: 1.2;
    overflow-wrap: anywhere;
}

/* INFORMATION CARDS */

.info-card {
    background: rgba(255,255,255,0.84);
    border: 1px solid rgba(255,255,255,0.96);
    border-radius: 18px;
    padding: 22px;
    min-height: 100px;
    box-shadow: 0 6px 19px rgba(85,75,145,0.06);
    margin-bottom: 10px;
}

.info-label {
    color: #8581A5;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 9px;
}

.info-value {
    color: #454276;
    font-size: 17px;
    font-weight: 750;
    overflow-wrap: anywhere;
}

/* FORM CONTAINERS */

.form-panel {
    background: rgba(255,255,255,0.80);
    border: 1px solid rgba(255,255,255,0.96);
    border-radius: 21px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 7px 22px rgba(85,75,145,0.06);
}

/* INPUT FIELDS */

div[data-testid="stTextInput"] label {
    color: #494B83 !important;
    font-weight: 650 !important;
}

div[data-testid="stTextInput"] input {
    border-radius: 11px;
    border: 1px solid #D8D5EC;
    background: rgba(255,255,255,0.95);
    min-height: 43px;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #8588D9;
    box-shadow: 0 0 0 2px rgba(133,136,217,0.13);
}

/* BUTTONS */

div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(
        110deg,
        #777BD0,
        #A18BD7
    );
    color: white;
    border: none;
    border-radius: 12px;
    min-height: 45px;
    font-weight: 700;
    transition: all 0.2s ease;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: linear-gradient(
        110deg,
        #626BC0,
        #8B7BCB
    );
    color: white;
    border: none;
    box-shadow: 0 5px 14px rgba(85,75,145,0.18);
}

/* SECURITY CARDS */

.security-card {
    background: rgba(255,255,255,0.85);
    border: 1px solid rgba(255,255,255,0.96);
    border-radius: 17px;
    padding: 19px;
    min-height: 95px;
    box-shadow: 0 5px 17px rgba(85,75,145,0.06);
}

.security-title {
    color: #494B83;
    font-size: 16px;
    font-weight: 750;
    margin-bottom: 7px;
}

.security-description {
    color: #8581A5;
    font-size: 13px;
    line-height: 1.6;
}

/* FOOTER */

.footer-text {
    text-align: center;
    color: #8581A5;
    font-size: 13px;
    padding: 22px 10px 10px;
    line-height: 1.8;
}

/* DIVIDER */

hr {
    border-color: rgba(120,115,180,0.20) !important;
}

/* ALERTS */

.stAlert {
    border-radius: 13px;
}

/* MOBILE */

@media (max-width: 768px) {

    .profile-header {
        padding: 25px 20px;
    }

    .profile-header h1 {
        font-size: 26px !important;
    }

    .profile-header p {
        font-size: 13px !important;
    }

    .section-heading {
        font-size: 19px;
    }

    .metric-card {
        padding: 15px;
        min-height: 115px;
    }

    .metric-value {
        font-size: 25px;
    }

    .info-card,
    .form-panel {
        padding: 17px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# PAGE HEADER
# =====================================================

st.html("""
<div class="profile-header">
    <div class="profile-tag">✨ CAREERLENS AI • PERSONAL SPACE</div>
    <h1>👤 Profile Settings</h1>
    <p>
        Your account, your information, your security.
        Manage your personal details and keep your account up to date.
    </p>
</div>
""")


# =====================================================
# ACCOUNT OVERVIEW
# =====================================================

st.markdown(
    '<div class="section-heading">📊 Account Overview</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2, gap="large")

with col1:
    st.html(f"""
    <div class="metric-card">
        <div class="metric-label">📄 Resumes Uploaded</div>
        <div class="metric-value">{resume_count}</div>
    </div>
    """)

with col2:
    st.html(f"""
    <div class="metric-card">
        <div class="metric-label">💼 Jobs Added</div>
        <div class="metric-value">{job_count}</div>
    </div>
    """)

col3, col4 = st.columns(2, gap="large")

with col3:
    st.html(f"""
    <div class="metric-card">
        <div class="metric-label">📈 Resume Analyses</div>
        <div class="metric-value">{analysis_count}</div>
    </div>
    """)

with col4:
    st.html(f"""
    <div class="metric-card">
        <div class="metric-label">🎯 Applications Tracked</div>
        <div class="metric-value">{application_count}</div>
    </div>
    """)


# =====================================================
# ACCOUNT INFORMATION
# =====================================================

st.markdown(
    '<div class="section-heading">🪪 Account Information</div>',
    unsafe_allow_html=True
)

info_col1, info_col2 = st.columns(2, gap="large")

with info_col1:
    st.html(f"""
    <div class="info-card">
        <div class="info-label">Account ID</div>
        <div class="info-value">#{escape(str(account_id))}</div>
    </div>
    """)

with info_col2:
    st.html(f"""
    <div class="info-card">
        <div class="info-label">Account Created</div>
        <div class="info-value">{escape(str(created_at))}</div>
    </div>
    """)


# =====================================================
# EDIT PROFILE
# =====================================================

st.markdown(
    '<div class="section-heading">✏️ Edit Profile</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="form-panel">', unsafe_allow_html=True)

with st.form("edit_profile_form"):

    st.markdown("**Update your personal information**")

    new_name = st.text_input(
        "Full Name",
        value=user_name,
        max_chars=80
    )

    new_email = st.text_input(
        "Email Address",
        value=user_email,
        max_chars=254
    )

    update_profile_button = st.form_submit_button(
        "💾 Save Profile Changes",
        use_container_width=True
    )

    if update_profile_button:

        new_name = new_name.strip()
        new_email = new_email.strip().lower()

        if not new_name or not new_email:
            st.error("Name and email cannot be empty.")

        elif len(new_name) < 2:
            st.error("Name must contain at least 2 characters.")

        elif not validate_email(new_email):
            st.error("Please enter a valid email address.")

        else:

            success, message = update_profile(
                new_name,
                new_email
            )

            if success:

                st.session_state["user_name"] = new_name
                st.session_state["user_email"] = new_email

                st.success(message)
                st.rerun()

            else:
                st.error(message)

st.markdown('</div>', unsafe_allow_html=True)


# =====================================================
# ACCOUNT SECURITY
# =====================================================

st.markdown(
    '<div class="section-heading">🔐 Account Security</div>',
    unsafe_allow_html=True
)

sec_col1, sec_col2 = st.columns(2, gap="large")

with sec_col1:
    st.html("""
    <div class="security-card">
        <div class="security-title">🔒 Password Protected</div>
        <div class="security-description">
            Your account password is securely hashed.
        </div>
    </div>
    """)

with sec_col2:
    st.html("""
    <div class="security-card">
        <div class="security-title">🛡️ Private Account</div>
        <div class="security-description">
            Your account information is linked to your user ID.
        </div>
    </div>
    """)


# =====================================================
# CHANGE PASSWORD
# =====================================================

st.markdown(
    '<div class="section-heading">🔑 Change Password</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="form-panel">', unsafe_allow_html=True)

with st.form("change_password_form"):

    st.markdown("**Keep your account secure**")

    current_password = st.text_input(
        "Current Password",
        type="password",
        max_chars=128
    )

    new_password = st.text_input(
        "New Password",
        type="password",
        max_chars=128
    )

    confirm_password = st.text_input(
        "Confirm New Password",
        type="password",
        max_chars=128
    )

    change_password_button = st.form_submit_button(
        "🔐 Update Password",
        use_container_width=True
    )

    if change_password_button:

        if not current_password or not new_password or not confirm_password:
            st.error("Please fill all password fields.")

        elif len(new_password) < 8:
            st.error(
                "New password must contain at least 8 characters."
            )

        elif new_password != confirm_password:
            st.error(
                "New password and confirmation do not match."
            )

        elif new_password == current_password:
            st.error(
                "New password must be different from current password."
            )

        elif not verify_password(
            current_password,
            stored_password_hash
        ):
            st.error("Current password is incorrect.")

        else:

            success = change_user_password(new_password)

            if success:

                st.success(
                    "Password changed successfully. Please login again."
                )

                logout_user(cookie_manager)
                st.session_state.clear()

                st.switch_page("pages/0_Login.py")

            else:
                st.error(
                    "Unable to change password. Please try again."
                )

st.markdown('</div>', unsafe_allow_html=True)


# =====================================================
# FOOTER AND NAVIGATION
# =====================================================

st.divider()


st.markdown("""
<div class="footer-text">
    <strong>CareerLens AI</strong>
    <br>
    Your Career • Your Journey • Your Future 🚀
</div>
""", unsafe_allow_html=True)

show_dashboard_button()