from database.models import Group
from utils.location import calculate_distance

GROUP_RADIUS_METERS = 500


def find_nearest_group(db, latitude: float, longitude: float):
    groups = db.query(Group).all()
    nearest = None
    nearest_distance = None
    for group in groups:
        distance = calculate_distance(
            latitude, longitude, group.center_latitude, group.center_longitude
        )
        if distance <= GROUP_RADIUS_METERS and (
            nearest_distance is None or distance < nearest_distance
        ):
            nearest = group
            nearest_distance = distance
    return nearest


def create_new_group(db, latitude: float, longitude: float):
    group = Group(center_latitude=latitude, center_longitude=longitude, total_users=0)
    db.add(group)
    db.flush()
    return group


def assign_user_to_group(db, latitude: float, longitude: float):
    group = find_nearest_group(db, latitude, longitude)
    if not group:
        group = create_new_group(db, latitude, longitude)
    group.total_users = (group.total_users or 0) + 1
    db.flush()
    return group

