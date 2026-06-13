import sys
from pathlib import Path

# Ensure the parent directory is in the Python path for module resolution
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from database.db import get_db, init_db
from database.models import Report, User
from utils.auth import require_login
from utils.pdf_generator import generate_complaint_pdf, reports_to_dataframe

st.set_page_config(page_title="Generate complaint | RoadVoice", page_icon=":material/map:", layout="wide")
if Path("assets/styles.css").exists():
    st.markdown(f"<style>{Path('assets/styles.css').read_text()}</style>", unsafe_allow_html=True)
init_db()
require_login()
db = get_db()
user = db.get(User, st.session_state.user_id)

st.title("Generate Community Complaint")
threshold = st.slider("Minimum support votes", 0, 20, 3)
reports = (
    db.query(Report)
    .filter(Report.group_id == user.group_id, Report.votes >= threshold)
    .order_by(Report.votes.desc())
    .all()
)
st.metric("Reports included", len(reports))
df = reports_to_dataframe(reports)
st.dataframe(df, use_container_width=True, hide_index=True)

if not reports:
    st.info("Lower the vote threshold or gather more support first.")
else:
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", csv, "roadvoice_complaint.csv", "text/csv")
    if st.button("Create PDF complaint", type="primary"):
        pdf_path = generate_complaint_pdf(reports, user.group_id)
        st.success("PDF generated.")
        with open(pdf_path, "rb") as handle:
            st.download_button("Download PDF", handle, Path(pdf_path).name, "application/pdf")
