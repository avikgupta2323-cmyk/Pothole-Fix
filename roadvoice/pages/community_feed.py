import sys
from pathlib import Path

# Ensure the parent directory is in the Python path for module resolution
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from database.crud import cast_vote
from database.db import get_db, init_db
from database.models import Report, User
from utils.auth import require_login

st.set_page_config(page_title="Community feed | RoadVoice", page_icon=":material/map:", layout="wide")
if Path("assets/styles.css").exists():
    st.markdown(f"<style>{Path('assets/styles.css').read_text()}</style>", unsafe_allow_html=True)
init_db()
require_login()
db = get_db()
user = db.get(User, st.session_state.user_id)

st.title("Community feed")
sort = st.selectbox("Sort by", ["Most voted", "Newest", "Severity"])
status = st.multiselect("Filter status", ["Pending", "Under Review", "Escalated", "Fixed"], default=["Pending", "Under Review", "Escalated"])
query = db.query(Report).filter(Report.group_id == user.group_id)
if status:
    query = query.filter(Report.status.in_(status))
reports = query.all()
severity_rank = {"Dangerous": 4, "High": 3, "Medium": 2, "Low": 1}
if sort == "Most voted":
    reports.sort(key=lambda r: r.votes, reverse=True)
elif sort == "Severity":
    reports.sort(key=lambda r: severity_rank.get(r.severity, 0), reverse=True)
else:
    reports.sort(key=lambda r: r.created_at, reverse=True)

for report in reports:
    with st.container(border=True):
        cols = st.columns([1, 3, 1])
        if report.image_path and Path(report.image_path).exists():
            cols[0].image(report.image_path, use_container_width=True)
        else:
            cols[0].info("No image")
        cols[1].markdown(f"### {report.road_name}")
        cols[1].write(report.description)
        cols[1].caption(f"{report.severity} · {report.status} · {report.created_at:%Y-%m-%d %H:%M}")
        cols[2].metric("Votes", report.votes)
        vote_type = cols[2].selectbox("Vote", ["I face this issue too", "Needs urgent fixing", "Already fixed"], key=f"vote-{report.report_id}")
        if cols[2].button("Submit vote", key=f"btn-{report.report_id}", use_container_width=True):
            ok, msg = cast_vote(db, user.user_id, report.report_id, vote_type)
            (st.success if ok else st.warning)(msg)
            st.rerun()

if not reports:
    st.info("No matching reports in this locality.")
