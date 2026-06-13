import uuid
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from database.db import Base


def new_id():
    return str(uuid.uuid4())


class Group(Base):
    __tablename__ = "groups"

    group_id = Column(String, primary_key=True, default=new_id)
    center_latitude = Column(Float, nullable=False)
    center_longitude = Column(Float, nullable=False)
    total_users = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    users = relationship("User", back_populates="group")
    reports = relationship("Report", back_populates="group")


class User(Base):
    __tablename__ = "users"

    user_id = Column(String, primary_key=True, default=new_id)
    full_name = Column(String(160), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    group_id = Column(String, ForeignKey("groups.group_id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    group = relationship("Group", back_populates="users")
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")
    votes = relationship("Vote", back_populates="user", cascade="all, delete-orphan")


class Report(Base):
    __tablename__ = "reports"

    report_id = Column(String, primary_key=True, default=new_id)
    user_id = Column(String, ForeignKey("users.user_id"), nullable=False, index=True)
    group_id = Column(String, ForeignKey("groups.group_id"), nullable=False, index=True)
    image_path = Column(String(500), nullable=True)
    description = Column(Text, nullable=False)
    road_name = Column(String(255), nullable=False, default="Unknown road")
    severity = Column(String(40), nullable=False, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    votes = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    status = Column(String(40), default="Pending", nullable=False, index=True)

    user = relationship("User", back_populates="reports")
    group = relationship("Group", back_populates="reports")
    vote_records = relationship("Vote", back_populates="report", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_reports_group_status_created", "group_id", "status", "created_at"),
    )


class Vote(Base):
    __tablename__ = "votes"

    vote_id = Column(String, primary_key=True, default=new_id)
    user_id = Column(String, ForeignKey("users.user_id"), nullable=False, index=True)
    report_id = Column(String, ForeignKey("reports.report_id"), nullable=False, index=True)
    vote_type = Column(String(80), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="votes")
    report = relationship("Report", back_populates="vote_records")

    __table_args__ = (
        UniqueConstraint("user_id", "report_id", name="uq_vote_user_report"),
    )


class Admin(Base):
    __tablename__ = "admins"

    admin_id = Column(String, primary_key=True, default=new_id)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

