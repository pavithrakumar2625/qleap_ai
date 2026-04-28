from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import DateTime, Enum as SqlEnum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.db.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Role(str, Enum):
    admin = "admin"
    agent = "agent"
    product_manager = "product_manager"


class TicketStatus(str, Enum):
    open = "open"
    pending = "pending"
    escalated = "escalated"
    resolved = "resolved"


class BugStatus(str, Enum):
    new = "new"
    triaged = "triaged"
    fixed = "fixed"


class FeedbackStatus(str, Enum):
    new = "new"
    reviewing = "reviewing"
    planned = "planned"
    released = "released"


class RoadmapStage(str, Enum):
    backlog = "backlog"
    next = "next"
    active = "active"
    shipped = "shipped"


class AIJobState(str, Enum):
    generated = "generated"
    failed = "failed"


class SubmissionType(str, Enum):
    support = "support"
    bug = "bug"
    feedback = "feedback"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    role: Mapped[Role] = mapped_column(SqlEnum(Role), default=Role.agent)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(120))
    customer_email: Mapped[str] = mapped_column(String(255), index=True)
    channel: Mapped[str] = mapped_column(String(40), default="in_app")
    subject: Mapped[str] = mapped_column(String(200))
    summary: Mapped[str] = mapped_column(Text)
    priority: Mapped[str] = mapped_column(String(40), default="medium")
    status: Mapped[TicketStatus] = mapped_column(SqlEnum(TicketStatus), default=TicketStatus.open)
    sentiment: Mapped[str] = mapped_column(String(40), default="neutral")
    assignee_name: Mapped[str] = mapped_column(String(120), default="Unassigned")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class BugReport(Base):
    __tablename__ = "bug_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(String(40), default="medium")
    status: Mapped[BugStatus] = mapped_column(SqlEnum(BugStatus), default=BugStatus.new)
    environment: Mapped[str] = mapped_column(String(120), default="production")
    attachments_summary: Mapped[str] = mapped_column(Text, default="")
    stack_trace: Mapped[str] = mapped_column(Text, default="")
    reporter_email: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class FeedbackItem(Base):
    __tablename__ = "feedback_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    detail: Mapped[str] = mapped_column(Text)
    theme: Mapped[str] = mapped_column(String(80), default="general")
    demand_score: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[FeedbackStatus] = mapped_column(SqlEnum(FeedbackStatus), default=FeedbackStatus.new)
    source: Mapped[str] = mapped_column(String(60), default="in_app")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class RoadmapItem(Base):
    __tablename__ = "roadmap_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    objective: Mapped[str] = mapped_column(Text)
    impact: Mapped[str] = mapped_column(String(120), default="medium")
    stage: Mapped[RoadmapStage] = mapped_column(SqlEnum(RoadmapStage), default=RoadmapStage.backlog)
    owner: Mapped[str] = mapped_column(String(120), default="Product")
    eta: Mapped[str] = mapped_column(String(60), default="TBD")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class AIAnalysis(Base):
    __tablename__ = "ai_analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    summary: Mapped[str] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(String(40), default="medium")
    root_causes: Mapped[str] = mapped_column(Text, default="[]")
    recommended_fixes: Mapped[str] = mapped_column(Text, default="[]")
    follow_up_questions: Mapped[str] = mapped_column(Text, default="[]")
    confidence: Mapped[int] = mapped_column(Integer, default=0)
    state: Mapped[AIJobState] = mapped_column(SqlEnum(AIJobState), default=AIJobState.generated)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    level: Mapped[str] = mapped_column(String(40), default="info")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor: Mapped[str] = mapped_column(String(120))
    action: Mapped[str] = mapped_column(String(120))
    target: Mapped[str] = mapped_column(String(120))
    detail: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class KnowledgeBaseArticle(Base):
    __tablename__ = "knowledge_base_articles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(80))
    excerpt: Mapped[str] = mapped_column(Text)
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class WidgetSubmission(Base):
    __tablename__ = "widget_submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    submission_type: Mapped[SubmissionType] = mapped_column(SqlEnum(SubmissionType), default=SubmissionType.support)
    customer_name: Mapped[str] = mapped_column(String(120))
    customer_email: Mapped[str] = mapped_column(String(255))
    subject: Mapped[str] = mapped_column(String(200))
    message: Mapped[str] = mapped_column(Text)
    page_url: Mapped[str] = mapped_column(String(255))
    metadata_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
