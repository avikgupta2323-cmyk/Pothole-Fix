import sys
from pathlib import Path

# Ensure the parent directory is in the Python path for module resolution
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from streamlit_folium import st_folium

from database.db import get_db, init_db
from database.models import Report, User
from utils.auth import require_login
from utils.map_utils import build_reports_map

st.set_page_config(page_title="Map | RoadVoice", page_icon=":material/map:", layout="wide")
if Path("assets/styles.css").exists():
    st.markdown(f"<style>{Path('assets/styles.css').read_text()}</style>", unsafe_allow_html=True)
init_db()
require_login()
db = get_db()
user = db.get(User, st.session_state.user_id)

st.title("Road damage map")
reports = db.query(Report).filter_by(group_id=user.group_id).all()
st_folium(build_reports_map(reports, user.latitude, user.longitude), height=650, use_container_width=True)
