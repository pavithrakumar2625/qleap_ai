import json

from passlib.context import CryptContext
from sqlalchemy import select

from src.core.config import settings
from src.db.database import SessionLocal
from src.models.entities import AIAnalysis, AuditEvent, BugReport, FeedbackItem, KnowledgeBaseArticle, Notification, RoadmapItem, Role, Ticket, TicketStatus, User

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def main() -> None:
    db = SessionLocal()
    try:
        if db.scalar(select(User).limit(1)):
            print("Seed data already exists.")
            return

        db.add(
            User(
                full_name=settings.admin_name,
                email=settings.admin_email,
                role=Role.admin,
                password_hash=pwd_context.hash(settings.admin_password),
            )
        )

        db.add_all(
            [
                Ticket(customer_name="Ava Brooks", customer_email="ava@northstar.app", channel="in_app", subject="Billing handoff delay", summary="AI answers are delayed before agent takeover.", priority="high", status=TicketStatus.open, sentiment="frustrated", assignee_name="Noah Chen"),
                Ticket(customer_name="Liam Roy", customer_email="liam@vector.io", channel="email", subject="Roadmap invite problem", summary="New stakeholder cannot open roadmap invitation.", priority="medium", status=TicketStatus.escalated, sentiment="neutral", assignee_name="Maya Patel"),
                Ticket(customer_name="Sofia Lee", customer_email="sofia@acme.dev", channel="in_app", subject="Widget overlaps CTA on mobile", summary="Messenger widget covers the bottom call-to-action on small screens.", priority="medium", status=TicketStatus.pending, sentiment="neutral", assignee_name="Diana Evans"),
            ]
        )

        db.add_all(
            [
                BugReport(title="Support inbox crashes on filter change", description="Switching filters can cause a white screen for some agents.", severity="high", environment="production", attachments_summary="Console log, browser metadata, screenshot", stack_trace="TypeError: Cannot read properties of undefined on filter mapping", reporter_email="qa@qleap.local"),
                BugReport(title="Roadmap reorder flashes duplicate cards", description="Quick drag reorder temporarily duplicates a roadmap card.", severity="medium", environment="staging", attachments_summary="Screen recording, reorder events", stack_trace="", reporter_email="product@qleap.local"),
            ]
        )

        db.add_all(
            [
                FeedbackItem(title="Need richer sentiment analytics", detail="Support leaders want weekly trends and negative sentiment alerts.", theme="analytics", demand_score=92, status="planned", source="email"),
                FeedbackItem(title="Add Slack connector", detail="Teams want support and roadmap updates in Slack.", theme="integrations", demand_score=88, status="reviewing", source="in_app"),
                FeedbackItem(title="Customize widget look and feel", detail="Brand teams need more control over launcher and typography.", theme="widget", demand_score=81, status="new", source="in_app"),
            ]
        )

        db.add_all(
            [
                RoadmapItem(title="SmartFix diagnostics workspace", objective="Give engineers one place to inspect AI bug analysis and diagnostics.", impact="high", stage="active", owner="Platform", eta="May 2026"),
                RoadmapItem(title="Email triage automation", objective="Route and label incoming support mail automatically.", impact="high", stage="next", owner="Support Ops", eta="June 2026"),
                RoadmapItem(title="Omnichannel adapter framework", objective="Prepare future channel connectors without rewriting the core conversation model.", impact="medium", stage="backlog", owner="Core API", eta="Q3 2026"),
            ]
        )

        db.add(
            AIAnalysis(
                title="Inbox crash SmartFix",
                summary="SmartFix isolated a reducer null-state transition when escalated records are absent in the current cache.",
                severity="high",
                root_causes=json.dumps(["Reducer assumes a populated filter payload", "Missing defensive reset on filter swap"]),
                recommended_fixes=json.dumps(["Add an empty-state object before mapping filters", "Add reducer regression coverage for empty escalated responses"]),
                follow_up_questions=json.dumps(["Does this affect custom views only?", "Was cache invalidation changed recently?"]),
                confidence=89,
                state="generated",
            )
        )

        db.add_all(
            [
                Notification(title="SmartFix trend spike", body="Crash-class bug reports rose this week. Review support escalations.", level="warning"),
                Notification(title="Roadmap review due", body="Feedback volume is shifting toward integrations and automation.", level="info"),
            ]
        )

        db.add_all(
            [
                AuditEvent(actor=settings.admin_name, action="seeded", target="workspace", detail="Initialized a qualified QLEAP workspace with operational sample data."),
                AuditEvent(actor="Maya Patel", action="escalated", target="ticket #2", detail="Escalated roadmap invite access issue to product operations."),
            ]
        )

        db.add_all(
            [
                KnowledgeBaseArticle(slug="smartfix-overview", title="How SmartFix AI works", category="SmartFix AI", excerpt="Understand how SmartFix interprets bugs and diagnostics.", body="SmartFix AI analyzes bug reports, diagnostics, and stack traces. It produces root-cause suggestions, recommended fixes, and follow-up questions for engineering teams."),
                KnowledgeBaseArticle(slug="support-inbox-guide", title="Working the support inbox", category="Support", excerpt="Handle real-time conversations and escalations effectively.", body="Use the support inbox to track user issues across in-app and email channels. Escalate product-impacting problems into bugs or feedback and keep the customer informed with clear status updates."),
                KnowledgeBaseArticle(slug="roadmap-from-feedback", title="Turning feedback into roadmap action", category="Product", excerpt="Connect customer demand to product delivery.", body="Cluster repeated requests into themes, score them by demand, and translate validated opportunities into roadmap items that product and engineering can execute."),
            ]
        )

        db.commit()
        print("QLEAP seed data inserted.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
