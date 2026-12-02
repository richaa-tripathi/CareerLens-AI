import os
import secrets
import streamlit as st
import extra_streamlit_components as stx

from datetime import datetime, timedelta, timezone

from database import (
    create_user_session,
    get_user_by_session,
    delete_user_session
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

COOKIE_NAME = "careerlens_session"
COOKIE_KEY = "career_lens_cookie_manager"
SESSION_DURATION_DAYS = 30

COOKIE_SECURE = (
    os.getenv("COOKIE_SECURE", "false").lower() == "true"
)


# --------------------------------------------------
# COOKIE MANAGER
# --------------------------------------------------

def get_cookie_manager():
    """
    Create one CookieManager for the currently
    executing page. app.py does not create one.
    """

    return stx.CookieManager(
        key=COOKIE_KEY
    )


# --------------------------------------------------
# SESSION STATE MANAGEMENT
# --------------------------------------------------

def clear_session_state():

    for key in [
        "logged_in",
        "user_id",
        "user_name",
        "user_email",
        "login_pending"
    ]:
        st.session_state.pop(key, None)


# --------------------------------------------------
# RESTORE LOGIN SESSION
# --------------------------------------------------

def restore_login(cookie_manager):

    # Existing active Streamlit session
    if (
        st.session_state.get("logged_in")
        and st.session_state.get("user_id")
    ):
        return True

    # Read browser cookie
    token = cookie_manager.get(COOKIE_NAME)

    # CookieManager may need its initial browser response.
    # Do not redirect before that first response arrives.
    if not token:

        if not st.session_state.get(
            "_career_cookie_initial_check"
        ):

            st.session_state[
                "_career_cookie_initial_check"
            ] = True

            st.info("Checking your saved login session...")

            st.stop()

        clear_session_state()
        return False

    if not isinstance(token, str):
        clear_session_state()
        return False

    # Verify token against database
    user = get_user_by_session(token)

    if not user:

        cookie_manager.delete(COOKIE_NAME)
        clear_session_state()

        return False

    # Restore user details
    st.session_state["logged_in"] = True
    st.session_state["user_id"] = user["id"]
    st.session_state["user_name"] = user["name"]
    st.session_state["user_email"] = user["email"]

    st.session_state.pop("login_pending", None)

    return True


# --------------------------------------------------
# START LOGIN SESSION
# --------------------------------------------------

def start_login_session(user_id, cookie_manager):

    # Remove previous session token if available
    old_token = cookie_manager.get(COOKIE_NAME)

    if old_token and isinstance(old_token, str):
        delete_user_session(old_token)

    # Generate secure token
    token = secrets.token_urlsafe(32)

    # Save hashed token in database
    create_user_session(user_id, token)

    # Set browser cookie for 30 days
    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(days=SESSION_DURATION_DAYS)
    )

    cookie_manager.set(
        cookie=COOKIE_NAME,
        val=token,
        path="/",
        expires_at=expires_at,
        secure=COOKIE_SECURE,
        same_site="lax"
    )

    # Save current login state
    st.session_state["logged_in"] = True
    st.session_state["user_id"] = user_id

    return token


# --------------------------------------------------
# LOGOUT USER
# --------------------------------------------------

def logout_user(cookie_manager):

    token = cookie_manager.get(COOKIE_NAME)

    if token and isinstance(token, str):
        delete_user_session(token)

    cookie_manager.delete(COOKIE_NAME)

    clear_session_state()

    st.rerun()