import sys
from pathlib import Path

# Ensure the parent directory is in the Python path for module resolution
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

from database.crud import create_report
from database.db import get_db, init_db
from database.models import User
from utils.auth import require_login
from utils.image_utils import predict_severity_placeholder, save_uploaded_image
from utils.location import location_capture_component, location_inputs

st.set_page_config(page_title="Report issue | RoadVoice", page_icon=":material/map:", layout="wide")
if Path("assets/styles.css").exists():
    st.markdown(f"<style>{Path('assets/styles.css').read_text()}</style>", unsafe_allow_html=True)
init_db()
require_login()
db = get_db()
user = db.get(User, st.session_state.user_id)

st.title("Report road damage")
st.caption("Capture evidence, describe the issue, and pin the location.")

with st.expander("Use current GPS", expanded=False):
    location_capture_component()

source = st.radio("Image source", ["Upload image", "Camera"], horizontal=True)
image_file = st.file_uploader("Upload road photo", type=["jpg", "jpeg", "png", "webp"]) if source == "Upload image" else st.camera_input("Take a photo")

with st.form("report_form"):
    road_name = st.text_input("Road name")
    description = st.text_area("Description", height=120)
    severity = st.select_slider("Severity level", options=["Low", "Medium", "High", "Dangerous"], value="Medium")
    latitude, longitude = location_inputs(user.latitude, user.longitude)
    anonymous = st.checkbox("Submit as anonymous in public feeds")
    submitted = st.form_submit_button("Submit report", type="primary", use_container_width=True)

if submitted:
    if not description.strip():
        st.error("Please describe the road damage.")
    else:
        try:
            image_path = save_uploaded_image(image_file)
            report = create_report(db, user, image_path, road_name, description, severity, latitude, longitude)
            st.success("Report submitted to your locality feed.")
            st.info(predict_severity_placeholder(image_path))
            st.page_link("pages/community_feed.py", label="View community feed")
        except Exception as exc:
            st.error(f"Could not submit report: {exc}")
