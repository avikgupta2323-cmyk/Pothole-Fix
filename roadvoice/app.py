import sys
from pathlib import Path

# Ensure the current directory is in the Python path for module resolution
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st

from database.crud import ensure_admin, seed_sample_data
from database.db import get_db, init_db
from utils.auth import logout

st.set_page_config(
    page_title="RoadVoice",
    page_icon=":material/map:",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css():
    css = Path("assets/styles.css")
    if css.exists():
        st.markdown(f"<style>{css.read_text()}</style>", unsafe_allow_html=True)


init_db()
db = get_db()
ensure_admin(db)
seed_sample_data(db)
load_css()

with st.sidebar:
    st.markdown("## RoadVoice")
    st.caption("Report. Vote. Improve.")
    if st.session_state.get("authenticated"):
        st.success(f"Signed in as {st.session_state.get('user_name')}")
        if st.button("Log out", use_container_width=True):
            logout()
            st.rerun()
    else:
        st.info("Sign in to report and vote with your locality.")
    st.divider()
    st.page_link("pages/login.py", label="Login")
    st.page_link("pages/signup.py", label="Sign up")
    st.page_link("pages/dashboard.py", label="Dashboard")
    st.page_link("pages/report_issue.py", label="Report issue")
    st.page_link("pages/community_feed.py", label="Community feed")
    st.page_link("pages/map_view.py", label="Map view")
    st.page_link("pages/generate_report.py", label="Generate complaint")
    st.page_link("pages/admin_panel.py", label="Admin panel")

st.markdown(
    """
    <div class="rv-hero">
      <div class="rv-brand">RoadVoice</div>
      <div class="rv-tagline">Report. Vote. Improve.</div>
      <p class="rv-muted">
      A civic issue reporting platform that groups nearby residents, maps road damage,
      and turns local support into clean complaint reports for authorities.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown('<div class="rv-card"><span class="rv-pill">GPS groups</span><h3>Find your locality</h3><p class="rv-muted">Residents within 500 meters are grouped automatically.</p></div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="rv-card"><span class="rv-pill">Evidence</span><h3>Upload or capture</h3><p class="rv-muted">Attach road photos, locations, descriptions, and severity.</p></div>', unsafe_allow_html=True)
with col3:
    st.markdown('<div class="rv-card"><span class="rv-pill">Action</span><h3>Vote and escalate</h3><p class="rv-muted">Prioritize urgent issues and generate a community complaint.</p></div>', unsafe_allow_html=True)

st.info("Demo login: demo@roadvoice.com / demo123. Admin: admin@roadvoice.com / admin123.")
