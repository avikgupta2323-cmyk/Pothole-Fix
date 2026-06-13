import re

import bcrypt
import streamlit as st

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    if not password or not password_hash:
        return False
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match((email or "").strip()))


def login_user(user):
    st.session_state.authenticated = True
    st.session_state.is_admin = False
    st.session_state.user_id = user.user_id
    st.session_state.user_name = user.full_name
    st.session_state.group_id = user.group_id


def login_admin(admin):
    st.session_state.authenticated = True
    st.session_state.is_admin = True
    st.session_state.user_id = admin.admin_id
    st.session_state.user_name = "RoadVoice Admin"
    st.session_state.group_id = None


def logout():
    for key in ["authenticated", "is_admin", "user_id", "user_name", "group_id"]:
        st.session_state.pop(key, None)


def require_login():
    if not st.session_state.get("authenticated"):
        st.warning("Please log in to continue.")
        st.page_link("pages/login.py", label="Go to login")
        st.stop()

