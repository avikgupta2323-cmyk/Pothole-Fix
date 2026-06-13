import streamlit as st
import streamlit.components.v1 as components
from geopy.distance import geodesic


def calculate_distance(lat1, lon1, lat2, lon2) -> float:
    return geodesic((lat1, lon1), (lat2, lon2)).meters


def location_capture_component():
    components.html(
        """
        <button id="rv-location" style="background:#f97316;color:white;border:0;
        padding:0.65rem 0.9rem;border-radius:8px;font-weight:700;cursor:pointer;">
        Detect current GPS location
        </button>
        <p id="rv-status" style="font-family:sans-serif;color:#cbd5e1;"></p>
        <script>
        const btn = document.getElementById("rv-location");
        const status = document.getElementById("rv-status");
        btn.onclick = () => {
          if (!navigator.geolocation) {
            status.innerText = "Browser geolocation is not available. Use manual input below.";
            return;
          }
          status.innerText = "Requesting permission...";
          navigator.geolocation.getCurrentPosition((pos) => {
            const lat = pos.coords.latitude.toFixed(6);
            const lon = pos.coords.longitude.toFixed(6);
            status.innerHTML = "Detected: <b>" + lat + ", " + lon +
              "</b>. Copy these values into the fields below.";
          }, () => {
            status.innerText = "Location permission was blocked. Use manual input below.";
          }, { enableHighAccuracy: true, timeout: 10000 });
        };
        </script>
        """,
        height=95,
    )


def location_inputs(default_lat=28.6139, default_lon=77.2090):
    col1, col2 = st.columns(2)
    with col1:
        lat = st.number_input("Latitude", value=float(default_lat), format="%.6f")
    with col2:
        lon = st.number_input("Longitude", value=float(default_lon), format="%.6f")
    return lat, lon

