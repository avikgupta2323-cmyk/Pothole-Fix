import sys
from pathlib import Path

# Ensure the parent directory is in the Python path for module resolution
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from database.crud import create_user
from database.db import get_db, init_db
from database.models import User
from utils.auth import is_valid_email, login_user
from utils.location import location_capture_component, location_inputs

st.set_page_config(page_title="Sign up | RoadVoice", page_icon=":material/map:", layout="centered")
if Path("assets/styles.css").exists():
    st.markdown(f"<style>{Path('assets/styles.css').read_text()}</style>", unsafe_allow_html=True)

init_db()
db = get_db()

st.title("Join RoadVoice")
st.caption("Your location helps us place you with nearby residents.")
with st.expander("Detect GPS automatically", expanded=True):
    location_capture_component()

with st.form("signup_form"):
    full_name = st.text_input("Full name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    confirm = st.text_input("Confirm password", type="password")
    latitude, longitude = location_inputs()
    submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)

if submitted:
    if not full_name.strip():
        st.error("Please enter your full name.")
    elif not is_valid_email(email):
        st.error("Please enter a valid email address.")
    elif len(password) < 6:
        st.error("Password must be at least 6 characters.")
    elif password != confirm:
        st.error("Passwords do not match.")
    elif db.query(User).filter_by(email=email.lower().strip()).first():
        st.error("An account already exists with this email.")
    else:
        try:
            user = create_user(db, full_name, email, password, latitude, longitude)
            login_user(user)
            st.success("Account created and locality group assigned.")
            st.switch_page("pages/dashboard.py")
        except Exception as exc:
            st.error(f"Signup failed: {exc}")
