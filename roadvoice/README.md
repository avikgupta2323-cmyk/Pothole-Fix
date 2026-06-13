# RoadVoice

RoadVoice is a Streamlit civic issue reporting app for potholes and road damage.

## Run locally

**From the root directory of the project:**

```bash
cd roadvoice
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

**Important:** Always run Streamlit from within the `roadvoice/` directory to ensure proper module imports and file uploads work correctly.

## Image Upload

The app supports image uploads for reporting road damage:
- **Upload image**: Select a JPG, PNG, or WEBP image from your device
- **Camera capture**: Take a photo directly using your device's camera
- Uploaded images are automatically:
  - Validated for correct format
  - Optimized and resized (max 1600x1600)
  - Saved with EXIF orientation correction
  - Converted to RGB format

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

