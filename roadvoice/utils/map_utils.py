import folium
from folium.plugins import HeatMap, MarkerCluster

SEVERITY_COLORS = {
    "Low": "green",
    "Medium": "blue",
    "High": "orange",
    "Dangerous": "red",
}


def build_reports_map(reports, user_lat=None, user_lon=None):
    center = [user_lat or 28.6139, user_lon or 77.2090]
    if reports:
        center = [reports[0].latitude, reports[0].longitude]

    fmap = folium.Map(location=center, zoom_start=14, tiles="CartoDB dark_matter")
    cluster = MarkerCluster().add_to(fmap)

    heat_points = []
    for report in reports:
        heat_points.append([report.latitude, report.longitude, max(report.votes, 1)])
        color = SEVERITY_COLORS.get(report.severity, "gray")
        popup = f"""
        <b>{report.road_name}</b><br>
        {report.description[:160]}<br>
        Severity: {report.severity}<br>
        Votes: {report.votes}<br>
        Status: {report.status}
        """
        folium.Marker(
            location=[report.latitude, report.longitude],
            popup=folium.Popup(popup, max_width=320),
            icon=folium.Icon(color=color, icon="exclamation-sign"),
        ).add_to(cluster)

    if heat_points:
        HeatMap(heat_points, radius=20, blur=18).add_to(fmap)

    if user_lat and user_lon:
        folium.Marker(
            location=[user_lat, user_lon],
            popup="Your location",
            icon=folium.Icon(color="cadetblue", icon="user"),
        ).add_to(fmap)
    return fmap

