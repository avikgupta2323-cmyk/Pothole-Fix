import sys
from pathlib import Path

# Ensure the parent directory is in the Python path for module resolution
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from database.crud import authenticate_admin, authenticate_user, ensure_admin
from database.db import get_db, init_db
from utils.auth import login_admin, login_user

st.set_page_config(page_title="Login | RoadVoice", page_icon=":material/map:", layout="centered")
if Path("assets/styles.css").exists():
    st.markdown(f"<style>{Path('assets/styles.css').read_text()}</style>", unsafe_allow_html=True)

init_db()
db = get_db()
ensure_admin(db)

st.title("Sign in")
mode = st.segmented_control("Account type", ["Resident", "Admin"], default="Resident")
email = st.text_input("Email")
password = st.text_input("Password", type="password")

if st.button("Log in", type="primary", use_container_width=True):
    if mode == "Admin":
        admin = authenticate_admin(db, email, password)
        if admin:
            login_admin(admin)
            st.success("Welcome back, admin.")
            st.switch_page("pages/admin_panel.py")
        st.error("Invalid admin credentials.")
    else:
        user = authenticate_user(db, email, password)
        if user:
            login_user(user)
            st.success("Welcome back.")
            st.switch_page("pages/dashboard.py")
        st.error("Invalid email or password.")

st.page_link("pages/signup.py", label="Create a resident account")
