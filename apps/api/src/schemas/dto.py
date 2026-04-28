from datetime import datetime
from typing import Any, List

from pydantic import BaseModel, ConfigDict, Field


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    model_config = ConfigDict(from_attributes=True)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class LoginRequest(BaseModel):
    email: str
    password: str


class TicketOut(BaseModel):
    id: int
    customer_name: str
    customer_email: str
    channel: str
    subject: str
    summary: str
    priority: str
    status: str
    sentiment: str
    assignee_name: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class BugOut(BaseModel):
    id: int
    title: str
    description: str
    severity: str
    status: str
    environment: str
    attachments_summary: str
    stack_trace: str
    reporter_email: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class FeedbackOut(BaseModel):
    id: int
    title: str
    detail: str
    theme: str
    demand_score: int
    status: str
    source: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class RoadmapOut(BaseModel):
    id: int
    title: str
    objective: str
    impact: str
    stage: str
    owner: str
    eta: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class NotificationOut(BaseModel):
    id: int
    title: str
    body: str
    level: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class AuditEventOut(BaseModel):
    id: int
    actor: str
    action: str
    target: str
    detail: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class AIAnalysisOut(BaseModel):
    id: int
    title: str
    summary: str
    severity: str
    root_causes: List[str]
    recommended_fixes: List[str]
    follow_up_questions: List[str]
    confidence: int = Field(ge=0, le=100)
    state: str
    created_at: datetime


class KnowledgeBaseArticleOut(BaseModel):
    id: int
    slug: str
    title: str
    category: str
    excerpt: str
    body: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class WidgetSubmissionOut(BaseModel):
    id: int
    submission_type: str
    customer_name: str
    customer_email: str
    subject: str
    message: str
    page_url: str
    metadata: dict[str, Any]
    created_at: datetime


class TicketCreate(BaseModel):
    customer_name: str
    customer_email: str
    subject: str
    summary: str
    channel: str = "in_app"
    priority: str = "medium"
    sentiment: str = "neutral"
    assignee_name: str = "Unassigned"


class BugCreate(BaseModel):
    title: str
    description: str
    severity: str = "medium"
    environment: str = "production"
    attachments_summary: str = ""
    stack_trace: str = ""
    reporter_email: str = ""


class FeedbackCreate(BaseModel):
    title: str
    detail: str
    theme: str = "general"
    demand_score: int = Field(default=0, ge=0, le=100)
    source: str = "in_app"


class RoadmapCreate(BaseModel):
    title: str
    objective: str
    impact: str = "medium"
    stage: str = "backlog"
    owner: str = "Product"
    eta: str = "TBD"


class SmartFixRequest(BaseModel):
    title: str
    description: str
    environment: str = "production"
    attachments_summary: str = ""
    stack_trace: str = ""


class WidgetSubmissionCreate(BaseModel):
    submission_type: str
    customer_name: str
    customer_email: str
    subject: str
    message: str
    page_url: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class DashboardMetrics(BaseModel):
    open_tickets: int
    escalated_tickets: int
    active_bugs: int
    pending_feedback: int
    roadmap_in_delivery: int
    ai_assists_today: int
    csat: str
    response_sla: str


class DashboardResponse(BaseModel):
    metrics: DashboardMetrics
    tickets: List[TicketOut]
    bugs: List[BugOut]
    feedback: List[FeedbackOut]
    roadmap: List[RoadmapOut]
    analyses: List[AIAnalysisOut]
    notifications: List[NotificationOut]
    audit_events: List[AuditEventOut]


class QualificationModule(BaseModel):
    name: str
    score: int = Field(ge=0, le=100)
    status: str
    evidence: List[str]


class QualificationReport(BaseModel):
    overall_status: str
    average_score: float
    readiness_summary: str
    modules: List[QualificationModule]
