import json
from datetime import datetime, timezone
from typing import Callable, List

from fastapi import APIRouter, Depends, Header, HTTPException
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from src.core.config import settings
from src.db.database import get_db
from src.models.entities import AIAnalysis, AuditEvent, BugReport, FeedbackItem, KnowledgeBaseArticle, Notification, RoadmapItem, Role, SubmissionType, Ticket, TicketStatus, User, WidgetSubmission
from src.schemas.dto import AIAnalysisOut, AuditEventOut, AuthResponse, BugCreate, BugOut, DashboardMetrics, DashboardResponse, FeedbackCreate, FeedbackOut, KnowledgeBaseArticleOut, LoginRequest, NotificationOut, QualificationReport, RoadmapCreate, RoadmapOut, SmartFixRequest, TicketCreate, TicketOut, UserOut, WidgetSubmissionCreate, WidgetSubmissionOut
from src.services.ai import groq_service
from src.services.qualification import build_qualification_report

router = APIRouter(prefix="/api")
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def _serialize_analysis(item: AIAnalysis) -> AIAnalysisOut:
    return AIAnalysisOut(
        id=item.id,
        title=item.title,
        summary=item.summary,
        severity=item.severity,
        root_causes=json.loads(item.root_causes or "[]"),
        recommended_fixes=json.loads(item.recommended_fixes or "[]"),
        follow_up_questions=json.loads(item.follow_up_questions or "[]"),
        confidence=item.confidence,
        state=item.state.value,
        created_at=item.created_at,
    )


def _serialize_widget(item: WidgetSubmission) -> WidgetSubmissionOut:
    return WidgetSubmissionOut(
        id=item.id,
        submission_type=item.submission_type.value,
        customer_name=item.customer_name,
        customer_email=item.customer_email,
        subject=item.subject,
        message=item.message,
        page_url=item.page_url,
        metadata=json.loads(item.metadata_json or "{}"),
        created_at=item.created_at,
    )


def _token(user: User) -> str:
    return jwt.encode(
        {
            "sub": str(user.id),
            "role": user.role.value,
            "exp": int(datetime.now(tz=timezone.utc).timestamp()) + 60 * 60 * settings.jwt_expiry_hours,
        },
        settings.jwt_secret,
        algorithm="HS256",
    )


def current_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required.")
    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
        user_id = int(payload["sub"])
    except (JWTError, KeyError, ValueError) as error:
        raise HTTPException(status_code=401, detail="Invalid or expired token.") from error
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found.")
    return user


def require_roles(*allowed: Role) -> Callable[[User], User]:
    def dependency(user: User = Depends(current_user)) -> User:
        if user.role not in allowed:
            raise HTTPException(status_code=403, detail="Permission denied.")
        return user
    return dependency


@router.get("/health")
def healthcheck(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "service": settings.app_name,
        "database": "ok",
        "ai_mode": "groq" if settings.groq_api_key else "fallback",
    }


@router.post("/auth/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    user = db.scalar(select(User).where(func.lower(User.email) == payload.email.strip().lower()))
    if not user or not pwd_context.verify(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return AuthResponse(access_token=_token(user), user=UserOut.model_validate(user))


@router.post("/auth/demo-login", response_model=AuthResponse)
def demo_login(db: Session = Depends(get_db)) -> AuthResponse:
    user = db.scalar(select(User).order_by(User.id))
    if not user:
        raise HTTPException(status_code=404, detail="No users found. Seed the database first.")
    return AuthResponse(access_token=_token(user), user=UserOut.model_validate(user))


@router.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(current_user)) -> UserOut:
    return UserOut.model_validate(user)


@router.get("/tickets", response_model=List[TicketOut])
def list_tickets(_: User = Depends(current_user), db: Session = Depends(get_db)) -> List[TicketOut]:
    return [TicketOut.model_validate(item) for item in db.scalars(select(Ticket).order_by(Ticket.created_at.desc())).all()]


@router.get("/bugs", response_model=List[BugOut])
def list_bugs(_: User = Depends(current_user), db: Session = Depends(get_db)) -> List[BugOut]:
    return [BugOut.model_validate(item) for item in db.scalars(select(BugReport).order_by(BugReport.created_at.desc())).all()]


@router.get("/feedback", response_model=List[FeedbackOut])
def list_feedback(_: User = Depends(current_user), db: Session = Depends(get_db)) -> List[FeedbackOut]:
    return [FeedbackOut.model_validate(item) for item in db.scalars(select(FeedbackItem).order_by(FeedbackItem.created_at.desc())).all()]


@router.get("/roadmap", response_model=List[RoadmapOut])
def list_roadmap(_: User = Depends(current_user), db: Session = Depends(get_db)) -> List[RoadmapOut]:
    return [RoadmapOut.model_validate(item) for item in db.scalars(select(RoadmapItem).order_by(RoadmapItem.created_at.desc())).all()]


@router.get("/ai/analyses", response_model=List[AIAnalysisOut])
def list_analyses(_: User = Depends(current_user), db: Session = Depends(get_db)) -> List[AIAnalysisOut]:
    return [_serialize_analysis(item) for item in db.scalars(select(AIAnalysis).order_by(AIAnalysis.created_at.desc())).all()]


@router.get("/notifications", response_model=List[NotificationOut])
def list_notifications(_: User = Depends(current_user), db: Session = Depends(get_db)) -> List[NotificationOut]:
    return [NotificationOut.model_validate(item) for item in db.scalars(select(Notification).order_by(Notification.created_at.desc())).all()]


@router.get("/audit-events", response_model=List[AuditEventOut])
def list_audit_events(_: User = Depends(current_user), db: Session = Depends(get_db)) -> List[AuditEventOut]:
    return [AuditEventOut.model_validate(item) for item in db.scalars(select(AuditEvent).order_by(AuditEvent.created_at.desc())).all()]


@router.get("/knowledge-base", response_model=List[KnowledgeBaseArticleOut])
def knowledge_base(db: Session = Depends(get_db)) -> List[KnowledgeBaseArticleOut]:
    return [KnowledgeBaseArticleOut.model_validate(item) for item in db.scalars(select(KnowledgeBaseArticle).order_by(KnowledgeBaseArticle.created_at.desc())).all()]


@router.get("/knowledge-base/{slug}", response_model=KnowledgeBaseArticleOut)
def knowledge_article(slug: str, db: Session = Depends(get_db)) -> KnowledgeBaseArticleOut:
    item = db.scalar(select(KnowledgeBaseArticle).where(KnowledgeBaseArticle.slug == slug))
    if not item:
        raise HTTPException(status_code=404, detail="Article not found.")
    return KnowledgeBaseArticleOut.model_validate(item)


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(_: User = Depends(current_user), db: Session = Depends(get_db)) -> DashboardResponse:
    metrics = DashboardMetrics(
        open_tickets=db.scalar(select(func.count()).select_from(Ticket).where(Ticket.status == TicketStatus.open)) or 0,
        escalated_tickets=db.scalar(select(func.count()).select_from(Ticket).where(Ticket.status == TicketStatus.escalated)) or 0,
        active_bugs=db.scalar(select(func.count()).select_from(BugReport)) or 0,
        pending_feedback=db.scalar(select(func.count()).select_from(FeedbackItem)) or 0,
        roadmap_in_delivery=db.scalar(select(func.count()).select_from(RoadmapItem).where(RoadmapItem.stage.in_(["active", "next"]))) or 0,
        ai_assists_today=db.scalar(select(func.count()).select_from(AIAnalysis)) or 0,
        csat="94%",
        response_sla="12m",
    )
    return DashboardResponse(
        metrics=metrics,
        tickets=[TicketOut.model_validate(item) for item in db.scalars(select(Ticket).order_by(Ticket.created_at.desc()).limit(6)).all()],
        bugs=[BugOut.model_validate(item) for item in db.scalars(select(BugReport).order_by(BugReport.created_at.desc()).limit(6)).all()],
        feedback=[FeedbackOut.model_validate(item) for item in db.scalars(select(FeedbackItem).order_by(FeedbackItem.created_at.desc()).limit(6)).all()],
        roadmap=[RoadmapOut.model_validate(item) for item in db.scalars(select(RoadmapItem).order_by(RoadmapItem.created_at.desc()).limit(6)).all()],
        analyses=[_serialize_analysis(item) for item in db.scalars(select(AIAnalysis).order_by(AIAnalysis.created_at.desc()).limit(6)).all()],
        notifications=[NotificationOut.model_validate(item) for item in db.scalars(select(Notification).order_by(Notification.created_at.desc()).limit(6)).all()],
        audit_events=[AuditEventOut.model_validate(item) for item in db.scalars(select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(6)).all()],
    )


@router.get("/qualification", response_model=QualificationReport)
def qualification(_: User = Depends(current_user), db: Session = Depends(get_db)) -> QualificationReport:
    metrics = DashboardMetrics(
        open_tickets=db.scalar(select(func.count()).select_from(Ticket).where(Ticket.status == TicketStatus.open)) or 0,
        escalated_tickets=db.scalar(select(func.count()).select_from(Ticket).where(Ticket.status == TicketStatus.escalated)) or 0,
        active_bugs=db.scalar(select(func.count()).select_from(BugReport)) or 0,
        pending_feedback=db.scalar(select(func.count()).select_from(FeedbackItem)) or 0,
        roadmap_in_delivery=db.scalar(select(func.count()).select_from(RoadmapItem).where(RoadmapItem.stage.in_(["active", "next"]))) or 0,
        ai_assists_today=db.scalar(select(func.count()).select_from(AIAnalysis)) or 0,
        csat="94%",
        response_sla="12m",
    )
    return build_qualification_report(
        metrics,
        db.scalars(select(Ticket)).all(),
        db.scalars(select(BugReport)).all(),
        db.scalars(select(FeedbackItem)).all(),
        db.scalars(select(RoadmapItem)).all(),
        db.scalars(select(AIAnalysis)).all(),
        db.scalars(select(Notification)).all(),
        db.scalars(select(AuditEvent)).all(),
    )


@router.post("/tickets", response_model=TicketOut, status_code=201)
def create_ticket(payload: TicketCreate, user: User = Depends(require_roles(Role.admin, Role.agent, Role.product_manager)), db: Session = Depends(get_db)) -> TicketOut:
    item = Ticket(**payload.model_dump())
    db.add(item)
    db.add(AuditEvent(actor=user.full_name, action="created", target="ticket", detail=f"Ticket '{payload.subject}' created."))
    db.commit()
    db.refresh(item)
    return TicketOut.model_validate(item)


@router.post("/bugs", response_model=BugOut, status_code=201)
def create_bug(payload: BugCreate, user: User = Depends(require_roles(Role.admin, Role.agent, Role.product_manager)), db: Session = Depends(get_db)) -> BugOut:
    item = BugReport(**payload.model_dump())
    db.add(item)
    db.add(Notification(title="New bug submitted", body=f"{payload.title} entered SmartFix triage.", level="warning" if payload.severity == "high" else "info"))
    db.add(AuditEvent(actor=user.full_name, action="submitted", target="bug", detail=f"Bug '{payload.title}' submitted."))
    db.commit()
    db.refresh(item)
    return BugOut.model_validate(item)


@router.post("/feedback", response_model=FeedbackOut, status_code=201)
def create_feedback(payload: FeedbackCreate, user: User = Depends(require_roles(Role.admin, Role.agent, Role.product_manager)), db: Session = Depends(get_db)) -> FeedbackOut:
    item = FeedbackItem(**payload.model_dump())
    db.add(item)
    db.add(AuditEvent(actor=user.full_name, action="captured", target="feedback", detail=f"Feedback '{payload.title}' captured."))
    db.commit()
    db.refresh(item)
    return FeedbackOut.model_validate(item)


@router.post("/roadmap", response_model=RoadmapOut, status_code=201)
def create_roadmap(payload: RoadmapCreate, user: User = Depends(require_roles(Role.admin, Role.product_manager)), db: Session = Depends(get_db)) -> RoadmapOut:
    item = RoadmapItem(**payload.model_dump())
    db.add(item)
    db.add(AuditEvent(actor=user.full_name, action="planned", target="roadmap", detail=f"Roadmap item '{payload.title}' added."))
    db.commit()
    db.refresh(item)
    return RoadmapOut.model_validate(item)


@router.post("/ai/smartfix-preview", response_model=AIAnalysisOut)
async def smartfix(payload: SmartFixRequest, user: User = Depends(require_roles(Role.admin, Role.agent, Role.product_manager)), db: Session = Depends(get_db)) -> AIAnalysisOut:
    result = await groq_service.analyze_bug(payload)
    item = AIAnalysis(
        title=payload.title,
        summary=result["summary"],
        severity=result["severity"],
        root_causes=json.dumps(result["root_causes"]),
        recommended_fixes=json.dumps(result["recommended_fixes"]),
        follow_up_questions=json.dumps(result["follow_up_questions"]),
        confidence=int(result["confidence"]),
        state="generated",
    )
    db.add(item)
    db.add(AuditEvent(actor=user.full_name, action="analyzed", target="smartfix", detail=f"SmartFix generated analysis for '{payload.title}'."))
    db.commit()
    db.refresh(item)
    return _serialize_analysis(item)


@router.post("/widget/submissions", response_model=WidgetSubmissionOut, status_code=201)
def create_widget_submission(payload: WidgetSubmissionCreate, db: Session = Depends(get_db)) -> WidgetSubmissionOut:
    submission_type = SubmissionType(payload.submission_type)
    item = WidgetSubmission(
        submission_type=submission_type,
        customer_name=payload.customer_name,
        customer_email=payload.customer_email,
        subject=payload.subject,
        message=payload.message,
        page_url=payload.page_url,
        metadata_json=json.dumps(payload.metadata),
    )
    db.add(item)
    if submission_type == SubmissionType.support:
        db.add(Ticket(customer_name=payload.customer_name, customer_email=payload.customer_email, subject=payload.subject, summary=payload.message, channel="widget", priority="medium", sentiment="neutral", assignee_name="Support Queue"))
    elif submission_type == SubmissionType.bug:
        db.add(BugReport(title=payload.subject, description=payload.message, severity="medium", environment="customer", attachments_summary="widget intake", stack_trace="", reporter_email=payload.customer_email))
    else:
        db.add(FeedbackItem(title=payload.subject, detail=payload.message, theme="customer", demand_score=70, source="widget"))
    db.add(Notification(title="New widget submission", body=f"{payload.subject} arrived from the embedded widget.", level="info"))
    db.commit()
    db.refresh(item)
    return _serialize_widget(item)
