import sys
from pathlib import Path

# Ensure the parent directory is in the Python path for module resolution
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import streamlit as st
from sqlalchemy import func
from streamlit_folium import st_folium

from database.db import get_db, init_db
from database.models import Group, Report, User
from utils.auth import require_login
from utils.map_utils import build_reports_map

st.set_page_config(page_title="Dashboard | RoadVoice", page_icon=":material/map:", layout="wide")
if Path("assets/styles.css").exists():
    st.markdown(f"<style>{Path('assets/styles.css').read_text()}</style>", unsafe_allow_html=True)
init_db()
require_login()
db = get_db()

if st.session_state.get("is_admin"):
    st.switch_page("pages/admin_panel.py")

user = db.get(User, st.session_state.user_id)
group = db.get(Group, user.group_id)
reports = db.query(Report).filter_by(group_id=user.group_id).order_by(Report.created_at.desc()).all()
votes_total = sum(r.votes for r in reports)

st.title(f"Welcome, {user.full_name.split()[0]}")
st.caption(f"Locality group {group.group_id[:8]} · {group.total_users} resident(s) · center {group.center_latitude:.5f}, {group.center_longitude:.5f}")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Local reports", len(reports))
c2.metric("Total votes", votes_total)
c3.metric("Residents grouped", group.total_users)
c4.metric("Escalated", sum(1 for r in reports if r.status == "Escalated"))

left, right = st.columns([1.35, 1])
with left:
    st.subheader("Nearby issue map")
    st_folium(build_reports_map(reports, user.latitude, user.longitude), height=470, use_container_width=True)
with right:
    st.subheader("Severity statistics")
    if reports:
        df = pd.DataFrame({"severity": [r.severity for r in reports]})
        st.bar_chart(df.value_counts("severity"))
    else:
        st.info("No reports in your locality yet.")
    st.subheader("Trending issues")
    for report in sorted(reports, key=lambda r: r.votes, reverse=True)[:4]:
        st.markdown(f"**{report.road_name}** · {report.severity} · {report.votes} votes")
        st.caption(report.description[:120])

st.subheader("Recent issues")
for report in reports[:6]:
    with st.container(border=True):
        cols = st.columns([1, 3, 1])
        if report.image_path and Path(report.image_path).exists():
            cols[0].image(report.image_path, use_container_width=True)
        else:
            cols[0].info("No image")
        cols[1].markdown(f"### {report.road_name}")
        cols[1].write(report.description)
        cols[1].caption(f"{report.created_at:%Y-%m-%d %H:%M}")
        cols[2].metric("Votes", report.votes)
        cols[2].write(report.status)
