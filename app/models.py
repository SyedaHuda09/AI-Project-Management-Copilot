from datetime import datetime, date
from sqlalchemy import String, Integer, Date, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base

class Project(Base):
    __tablename__ = "projects"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    owner: Mapped[str] = mapped_column(String(120), default="Delivery Team")
    status: Mapped[str] = mapped_column(String(30), default="active")
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    description: Mapped[str] = mapped_column(Text, default="")

class Issue(Base):
    __tablename__ = "issues"
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    key: Mapped[str] = mapped_column(String(40), unique=True)
    summary: Mapped[str] = mapped_column(String(240))
    status: Mapped[str] = mapped_column(String(40), default="To Do")
    priority: Mapped[str] = mapped_column(String(30), default="Medium")
    assignee: Mapped[str] = mapped_column(String(120), default="Unassigned")
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    blocked: Mapped[bool] = mapped_column(Boolean, default=False)
    story_points: Mapped[int] = mapped_column(Integer, default=3)

class Approval(Base):
    __tablename__ = "approvals"
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    payload_json: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    result: Mapped[str] = mapped_column(Text, default="")

class JiraConnection(Base):
    __tablename__ = "jira_connections"
    id: Mapped[int] = mapped_column(primary_key=True)
    cloud_id: Mapped[str] = mapped_column(String(160))
    site_name: Mapped[str] = mapped_column(String(240), default="")
    access_token: Mapped[str] = mapped_column(Text)
    refresh_token: Mapped[str] = mapped_column(Text, default="")
    expires_at: Mapped[int] = mapped_column(Integer, default=0)
