import sys
from pathlib import Path

# Ensure the parent directory is in the Python path for module resolution
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import streamlit as st

from database.crud import delete_report
from database.db import get_db, init_db
from database.models import Group, Report, User
from utils.auth import require_login
from utils.pdf_generator import reports_to_dataframe

st.set_page_config(page_title="Admin | RoadVoice", page_icon=":material/map:", layout="wide")
if Path("assets/styles.css").exists():
    st.markdown(f"<style>{Path('assets/styles.css').read_text()}</style>", unsafe_allow_html=True)
init_db()
require_login()
if not st.session_state.get("is_admin"):
    st.error("Admin access required.")
    st.stop()

db = get_db()
st.title("Admin panel")
tabs = st.tabs(["Overview", "Reports", "Groups", "Exports"])

with tabs[0]:
    c1, c2, c3 = st.columns(3)
    c1.metric("Groups", db.query(Group).count())
    c2.metric("Users", db.query(User).count())
    c3.metric("Reports", db.query(Report).count())
    reports = db.query(Report).all()
    if reports:
        st.bar_chart(pd.DataFrame({"status": [r.status for r in reports]}).value_counts("status"))

with tabs[1]:
    reports = db.query(Report).order_by(Report.created_at.desc()).all()
    for report in reports:
        with st.container(border=True):
            cols = st.columns([3, 1, 1])
            cols[0].markdown(f"### {report.road_name}")
            cols[0].write(report.description)
            cols[0].caption(f"{report.severity} · {report.votes} votes · group {report.group_id[:8]}")
            new_status = cols[1].selectbox(
                "Status",
                ["Pending", "Under Review", "Escalated", "Fixed"],
                index=["Pending", "Under Review", "Escalated", "Fixed"].index(report.status),
                key=f"status-{report.report_id}",
            )
            if cols[1].button("Update", key=f"update-{report.report_id}"):
                report.status = new_status
                db.commit()
                st.success("Status updated.")
                st.rerun()
            if cols[2].button("Remove fake", key=f"delete-{report.report_id}"):
                delete_report(db, report.report_id)
                st.warning("Report removed.")
                st.rerun()

with tabs[2]:
    groups = db.query(Group).all()
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Group ID": g.group_id,
                    "Center latitude": g.center_latitude,
                    "Center longitude": g.center_longitude,
                    "Users": g.total_users,
                    "Created": g.created_at,
                }
                for g in groups
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )

with tabs[3]:
    reports = db.query(Report).all()
    df = reports_to_dataframe(reports)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Export reports CSV", df.to_csv(index=False), "roadvoice_all_reports.csv", "text/csv")
