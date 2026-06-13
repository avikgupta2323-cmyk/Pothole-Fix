from pathlib import Path

from sqlalchemy import func

from database.models import Admin, Report, User, Vote
from utils.auth import hash_password, verify_password
from utils.grouping import assign_user_to_group


def ensure_admin(db):
    admin = db.query(Admin).filter_by(email="admin@roadvoice.com").first()
    if not admin:
        db.add(Admin(email="admin@roadvoice.com", password_hash=hash_password("admin123")))
        db.commit()


def create_user(db, full_name, email, password, latitude, longitude):
    group = assign_user_to_group(db, latitude, longitude)
    user = User(
        full_name=full_name.strip(),
        email=email.lower().strip(),
        password_hash=hash_password(password),
        latitude=latitude,
        longitude=longitude,
        group_id=group.group_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db, email, password):
    user = db.query(User).filter(func.lower(User.email) == email.lower().strip()).first()
    if user and verify_password(password, user.password_hash):
        return user
    return None


def authenticate_admin(db, email, password):
    admin = db.query(Admin).filter(func.lower(Admin.email) == email.lower().strip()).first()
    if admin and verify_password(password, admin.password_hash):
        return admin
    return None


def create_report(db, user, image_path, road_name, description, severity, latitude, longitude):
    report = Report(
        user_id=user.user_id,
        group_id=user.group_id,
        image_path=image_path,
        road_name=road_name.strip() or "Unknown road",
        description=description.strip(),
        severity=severity,
        latitude=latitude,
        longitude=longitude,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def cast_vote(db, user_id, report_id, vote_type):
    existing = db.query(Vote).filter_by(user_id=user_id, report_id=report_id).first()
    if existing:
        return False, "You have already voted on this issue."
    vote = Vote(user_id=user_id, report_id=report_id, vote_type=vote_type)
    report = db.get(Report, report_id)
    if vote_type == "Already fixed":
        report.status = "Fixed"
    else:
        report.votes = (report.votes or 0) + (2 if vote_type == "Needs urgent fixing" else 1)
    db.add(vote)
    db.commit()
    return True, "Vote recorded. Thanks for strengthening the signal."


def delete_report(db, report_id):
    report = db.get(Report, report_id)
    if report:
        if report.image_path and Path(report.image_path).exists():
            Path(report.image_path).unlink(missing_ok=True)
        db.delete(report)
        db.commit()


def seed_sample_data(db):
    if db.query(User).first():
        return
    demo = create_user(db, "Demo Resident", "demo@roadvoice.com", "demo123", 28.6139, 77.2090)
    samples = [
        ("Ring Road", "Large pothole near the bus stop causing two-wheelers to swerve.", "High", 28.6145, 77.2086, 8),
        ("Market Lane", "Broken surface outside the market entrance.", "Medium", 28.6128, 77.2101, 4),
        ("School Road", "Deep crater collects water after rain.", "Dangerous", 28.6152, 77.2112, 13),
    ]
    for road, desc, sev, lat, lon, votes in samples:
        report = create_report(db, demo, None, road, desc, sev, lat, lon)
        report.votes = votes
    db.commit()
