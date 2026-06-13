# RoadVoice

RoadVoice is a Streamlit civic issue reporting app for potholes and road damage.

## Run locally

```bash
cd roadvoice
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Demo accounts

- Resident: `demo@roadvoice.com` / `demo123`
- Admin: `admin@roadvoice.com` / `admin123`

## What is included

- Signup and login with bcrypt password hashing
- Browser GPS prompt plus manual latitude/longitude fallback
- Automatic 500 meter locality grouping with geopy
- Pothole reports with image upload or camera capture
- Locality feed, duplicate vote prevention, status tracking
- Folium map markers and heatmap layer
- PDF and CSV complaint generation
- Admin panel for analytics, status updates, exports, and fake report removal
- Sample data seeded on first launch

