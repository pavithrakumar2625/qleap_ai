import type { FormEvent, ReactNode } from "react";
import { useEffect, useState } from "react";

import { createBug, createFeedback, createRoadmap, createTicket, getCurrentUser, getDashboard, getQualification, getStoredToken, login, previewSmartFix, setStoredToken } from "./lib/api";
import type { Analysis, BugInput, DashboardData, FeedbackInput, QualificationReport, RoadmapInput, SmartFixPayload, TicketInput, User } from "./lib/types";

const sections = ["Overview", "Inbox", "Bugs", "Feedback", "Roadmap", "SmartFix AI", "Qualification", "Operations"] as const;
type Section = (typeof sections)[number];
type ThemeMode = "dark" | "light";

const ticketSeed: TicketInput = { customer_name: "Mia Johnson", customer_email: "mia@northstar.app", subject: "Roadmap invite opens an expired link", summary: "The invite token is expired for new stakeholders.", channel: "email", priority: "high", sentiment: "frustrated", assignee_name: "Maya Patel" };
const bugSeed: BugInput = { title: "Support inbox crashes on filter change", description: "Switching from open to escalated filters causes a white screen.", severity: "high", environment: "production", attachments_summary: "Console log, screenshot, browser metadata", stack_trace: "TypeError: Cannot read properties of undefined on filter mapping", reporter_email: "qa@qleap.local" };
const feedbackSeed: FeedbackInput = { title: "Need account-level sentiment alerts", detail: "Support leaders want weekly spikes and account-level negative sentiment alerts.", theme: "analytics", demand_score: 86, source: "in_app" };
const roadmapSeed: RoadmapInput = { title: "Guided escalation playbooks", objective: "Standardize escalation flows from support to product and engineering.", impact: "high", stage: "next", owner: "Support Ops", eta: "July 2026" };

export default function App() {
  const [section, setSection] = useState<Section>("Overview");
  const [theme, setTheme] = useState<ThemeMode>("dark");
  const [user, setUser] = useState<User | null>(null);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [qualification, setQualification] = useState<QualificationReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [ticketForm, setTicketForm] = useState<TicketInput>(ticketSeed);
  const [bugForm, setBugForm] = useState<BugInput>(bugSeed);
  const [feedbackForm, setFeedbackForm] = useState<FeedbackInput>(feedbackSeed);
  const [roadmapForm, setRoadmapForm] = useState<RoadmapInput>(roadmapSeed);
  const [smartFixForm, setSmartFixForm] = useState<SmartFixPayload>(bugSeed);
  const [smartFixResult, setSmartFixResult] = useState<Analysis | null>(null);
  const [loginForm, setLoginForm] = useState({ email: "admin@qleap.local", password: "" });
  const [authenticating, setAuthenticating] = useState(false);

  useEffect(() => {
    const stored = window.localStorage.getItem("qleap-theme");
    if (stored === "dark" || stored === "light") setTheme(stored);
  }, []);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    window.localStorage.setItem("qleap-theme", theme);
  }, [theme]);

  useEffect(() => {
    void bootstrap();
  }, []);

  async function bootstrap() {
    try {
      const token = getStoredToken();
      if (!token) {
        return;
      }
      await refresh();
    } catch (err) {
      setStoredToken(null);
      setError(err instanceof Error ? err.message : "Unable to initialize QLEAP.");
    } finally {
      setLoading(false);
    }
  }

  async function refresh() {
    const [me, dashboardData, qualificationData] = await Promise.all([getCurrentUser(), getDashboard(), getQualification()]);
    setUser(me);
    setDashboard(dashboardData);
    setQualification(qualificationData);
  }

  async function submit<T>(action: () => Promise<T>) {
    setError(null);
    await action();
    await refresh();
  }

  async function handleTicket(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await submit(() => createTicket(ticketForm));
  }

  async function handleBug(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await submit(() => createBug(bugForm));
    setSmartFixForm(bugForm);
  }

  async function handleFeedback(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await submit(() => createFeedback(feedbackForm));
  }

  async function handleRoadmap(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await submit(() => createRoadmap(roadmapForm));
  }

  async function handleSmartFix(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    try {
      const result = await previewSmartFix(smartFixForm);
      setSmartFixResult(result);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "SmartFix failed.");
    }
  }

  async function handleLogin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setAuthenticating(true);
    setError(null);
    try {
      const auth = await login(loginForm.email, loginForm.password);
      setStoredToken(auth.access_token);
      setUser(auth.user);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed.");
    } finally {
      setAuthenticating(false);
    }
  }

  function handleLogout() {
    setStoredToken(null);
    setUser(null);
    setDashboard(null);
    setQualification(null);
    setSmartFixResult(null);
  }

  if (loading) return <div className="app-shell solo"><section className="panel">Loading QLEAP...</section></div>;
  if (!user || !dashboard || !qualification) {
    return (
      <div className="app-shell solo">
        <section className="panel auth-panel">
          <div className="panel-header">
            <div>
              <h3>Sign In To QLEAP</h3>
              <p>Use your operator credentials to access the support, product, and SmartFix workspace.</p>
            </div>
          </div>
          {error && <div className="panel error">{error}</div>}
          <form className="smartfix-form" onSubmit={handleLogin}>
            <label>
              <span>Email</span>
              <input value={loginForm.email} onChange={(e) => setLoginForm({ ...loginForm, email: e.target.value })} />
            </label>
            <label>
              <span>Password</span>
              <input type="password" value={loginForm.password} onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })} />
            </label>
            <button className="primary-button" disabled={authenticating} type="submit">
              {authenticating ? "Signing In..." : "Sign In"}
            </button>
          </form>
        </section>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <div className="brand-mark">QL</div>
          <h1>QLEAP</h1>
          <p>Customer support, bug intelligence, product feedback, roadmap execution, and SmartFix AI in one professional cockpit.</p>
        </div>
        <nav>
          {sections.map((item) => (
            <button key={item} type="button" className={item === section ? "nav-item active" : "nav-item"} onClick={() => setSection(item)}>
              {item}
            </button>
          ))}
        </nav>
        <div className="sidebar-card">
          <strong>{user.full_name}</strong>
          <span>{user.role} • qualification score {qualification.average_score}%</span>
          <button className="theme-toggle logout-button" type="button" onClick={handleLogout}>
            Sign Out
          </button>
        </div>
      </aside>

      <main className="main-content">
        <section className="hero">
          <div>
            <span className="eyebrow">Improved from Gleap, rebuilt around SmartFix AI</span>
            <h2>Manage support, transform bugs into fixes, and connect feedback directly to product decisions.</h2>
          </div>
          <div className="hero-panel">
            <button className="theme-toggle" type="button" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
              {theme === "dark" ? "Switch to Light" : "Switch to Dark"}
            </button>
            <div><span>Channels</span><strong>In-app + Email + Widget intake</strong></div>
            <div><span>AI mode</span><strong>Groq SmartFix with fallback resilience</strong></div>
          </div>
        </section>

        {error && <section className="panel error">{error}</section>}

        <section className="metric-grid">
          <MetricCard label="Open Tickets" value={String(dashboard.metrics.open_tickets)} hint={dashboard.metrics.response_sla + " SLA"} />
          <MetricCard label="Escalations" value={String(dashboard.metrics.escalated_tickets)} hint="Product attention" />
          <MetricCard label="Active Bugs" value={String(dashboard.metrics.active_bugs)} hint="Engineering triage" />
          <MetricCard label="Pending Feedback" value={String(dashboard.metrics.pending_feedback)} hint="Demand insights" />
          <MetricCard label="Roadmap In Motion" value={String(dashboard.metrics.roadmap_in_delivery)} hint="Execution" />
          <MetricCard label="Qualification" value={`${qualification.average_score}%`} hint={`CSAT ${dashboard.metrics.csat}`} />
        </section>

        {section === "Overview" && (
          <div className="content-grid two-up">
            <DataPanel title="Inbox Snapshot" subtitle="Customer interactions needing action">
              {dashboard.tickets.map((item) => <ListRow key={item.id} title={item.subject} meta={`${item.customer_name} • ${item.channel} • ${item.priority}`} detail={item.summary} badge={item.status} />)}
            </DataPanel>
            <DataPanel title="SmartFix Queue" subtitle="Recent AI diagnosis results">
              {dashboard.analyses.map((item) => <ListRow key={item.id} title={item.title} meta={`Confidence ${item.confidence}%`} detail={item.summary} badge={item.severity} />)}
            </DataPanel>
            <DataPanel title="Feedback Themes" subtitle="Signals translated into product direction">
              {dashboard.feedback.map((item) => <ListRow key={item.id} title={item.title} meta={`${item.theme} • demand ${item.demand_score}`} detail={item.detail} badge={item.status} />)}
            </DataPanel>
            <DataPanel title="Qualification Status" subtitle={qualification.readiness_summary}>
              {qualification.modules.map((item) => <MetricStrip key={item.name} title={item.name} value={`${item.score}%`} detail={item.evidence[0]} />)}
            </DataPanel>
          </div>
        )}

        {section === "Inbox" && <TwoColumn list={dashboard.tickets.map((item) => <ListRow key={item.id} title={item.subject} meta={`${item.customer_name} • ${item.assignee_name}`} detail={item.summary} badge={item.status} />)} form={<SupportForm form={ticketForm} setForm={setTicketForm} onSubmit={handleTicket} />} title="Support Inbox" subtitle="Unified in-app and email queue" formTitle="Capture Ticket" formSubtitle="Add a new support request" />}
        {section === "Bugs" && <TwoColumn list={dashboard.bugs.map((item) => <ListRow key={item.id} title={item.title} meta={`${item.environment} • ${item.severity}`} detail={item.description} badge={item.status} />)} form={<BugForm form={bugForm} setForm={setBugForm} onSubmit={handleBug} />} title="Bug Intelligence" subtitle="Diagnostics-rich engineering intake" formTitle="Submit Bug" formSubtitle="Capture a new issue for SmartFix and engineering" />}
        {section === "Feedback" && <TwoColumn list={dashboard.feedback.map((item) => <ListRow key={item.id} title={item.title} meta={`${item.theme} • ${item.source}`} detail={item.detail} badge={item.status} />)} form={<FeedbackForm form={feedbackForm} setForm={setFeedbackForm} onSubmit={handleFeedback} />} title="Feedback Board" subtitle="Demand-driven product insight" formTitle="Capture Feedback" formSubtitle="Turn requests into structured product signals" />}
        {section === "Roadmap" && <TwoColumn list={dashboard.roadmap.map((item) => <ListRow key={item.id} title={item.title} meta={`${item.owner} • ${item.eta}`} detail={item.objective} badge={item.stage} />)} form={<RoadmapForm form={roadmapForm} setForm={setRoadmapForm} onSubmit={handleRoadmap} />} title="Roadmap Delivery" subtitle="From insight to execution" formTitle="Add Roadmap Item" formSubtitle="Convert validated opportunities into delivery work" />}

        {section === "SmartFix AI" && (
          <div className="content-grid smartfix-layout">
            <FormPanel title="SmartFix Preview" subtitle="Analyze a bug report with diagnostics" onSubmit={handleSmartFix}>
              <label><span>Bug title</span><input value={smartFixForm.title} onChange={(e) => setSmartFixForm({ ...smartFixForm, title: e.target.value })} /></label>
              <label><span>Description</span><textarea rows={4} value={smartFixForm.description} onChange={(e) => setSmartFixForm({ ...smartFixForm, description: e.target.value })} /></label>
              <div className="form-row">
                <label><span>Environment</span><input value={smartFixForm.environment} onChange={(e) => setSmartFixForm({ ...smartFixForm, environment: e.target.value })} /></label>
                <label><span>Diagnostics</span><input value={smartFixForm.attachments_summary} onChange={(e) => setSmartFixForm({ ...smartFixForm, attachments_summary: e.target.value })} /></label>
              </div>
              <label><span>Stack trace</span><textarea rows={5} value={smartFixForm.stack_trace} onChange={(e) => setSmartFixForm({ ...smartFixForm, stack_trace: e.target.value })} /></label>
              <button className="primary-button" type="submit">Run SmartFix</button>
            </FormPanel>
            <section className="panel">
              <div className="panel-header"><div><h3>Analysis Result</h3><p>Structured diagnosis for faster engineering handoff.</p></div></div>
              {smartFixResult ? <AnalysisView analysis={smartFixResult} /> : <p className="empty-copy">Run SmartFix to generate analysis.</p>}
            </section>
          </div>
        )}

        {section === "Qualification" && (
          <div className="content-grid two-up">
            <DataPanel title="McCall Quality Modules" subtitle={qualification.readiness_summary}>
              {qualification.modules.map((item) => (
                <article className="qualification-card" key={item.name}>
                  <div className="row-head"><h4>{item.name}</h4><span className="badge">{item.status}</span></div>
                  <strong>{item.score}%</strong>
                  <ul className="info-list">{item.evidence.map((e) => <li key={e}>{e}</li>)}</ul>
                </article>
              ))}
            </DataPanel>
            <DataPanel title="Operational Readiness" subtitle="Qualified product posture">
              <MetricStrip title="Correctness" value="Typed" detail="Structured DTOs and validated API workflows." />
              <MetricStrip title="Reliability" value="Stable" detail="Stable startup scripts and AI fallback behavior." />
              <MetricStrip title="Usability" value="Polished" detail="Professional responsive UX with theme switching." />
              <MetricStrip title="Testability" value="Checked" detail="API, functional, and performance checks are included." />
            </DataPanel>
          </div>
        )}

        {section === "Operations" && (
          <div className="content-grid two-up">
            <DataPanel title="Notifications" subtitle="Operational awareness">
              {dashboard.notifications.map((item) => <ListRow key={item.id} title={item.title} meta={item.level} detail={item.body} badge="notice" />)}
            </DataPanel>
            <DataPanel title="Audit Trail" subtitle="Traceable activity">
              {dashboard.audit_events.map((item) => <ListRow key={item.id} title={`${item.actor} ${item.action}`} meta={item.target} detail={item.detail} badge="audit" />)}
            </DataPanel>
          </div>
        )}
      </main>
    </div>
  );
}

function TwoColumn({ list, form, title, subtitle, formTitle, formSubtitle }: { list: ReactNode; form: ReactNode; title: string; subtitle: string; formTitle: string; formSubtitle: string }) {
  return <div className="content-grid smartfix-layout"><DataPanel title={title} subtitle={subtitle}>{list}</DataPanel><FormPanel title={formTitle} subtitle={formSubtitle}>{form}</FormPanel></div>;
}

function SupportForm({ form, setForm, onSubmit }: { form: TicketInput; setForm: (value: TicketInput) => void; onSubmit: (event: FormEvent<HTMLFormElement>) => Promise<void> }) {
  return <FormPanelBody onSubmit={onSubmit}>
    <label><span>Customer name</span><input value={form.customer_name} onChange={(e) => setForm({ ...form, customer_name: e.target.value })} /></label>
    <label><span>Customer email</span><input value={form.customer_email} onChange={(e) => setForm({ ...form, customer_email: e.target.value })} /></label>
    <label><span>Subject</span><input value={form.subject} onChange={(e) => setForm({ ...form, subject: e.target.value })} /></label>
    <label><span>Summary</span><textarea rows={4} value={form.summary} onChange={(e) => setForm({ ...form, summary: e.target.value })} /></label>
    <button className="primary-button" type="submit">Add Ticket</button>
  </FormPanelBody>;
}

function BugForm({ form, setForm, onSubmit }: { form: BugInput; setForm: (value: BugInput) => void; onSubmit: (event: FormEvent<HTMLFormElement>) => Promise<void> }) {
  return <FormPanelBody onSubmit={onSubmit}>
    <label><span>Bug title</span><input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></label>
    <label><span>Description</span><textarea rows={4} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></label>
    <label><span>Diagnostics summary</span><input value={form.attachments_summary} onChange={(e) => setForm({ ...form, attachments_summary: e.target.value })} /></label>
    <label><span>Stack trace</span><textarea rows={4} value={form.stack_trace} onChange={(e) => setForm({ ...form, stack_trace: e.target.value })} /></label>
    <button className="primary-button" type="submit">Submit Bug</button>
  </FormPanelBody>;
}

function FeedbackForm({ form, setForm, onSubmit }: { form: FeedbackInput; setForm: (value: FeedbackInput) => void; onSubmit: (event: FormEvent<HTMLFormElement>) => Promise<void> }) {
  return <FormPanelBody onSubmit={onSubmit}>
    <label><span>Title</span><input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></label>
    <label><span>Detail</span><textarea rows={4} value={form.detail} onChange={(e) => setForm({ ...form, detail: e.target.value })} /></label>
    <label><span>Theme</span><input value={form.theme} onChange={(e) => setForm({ ...form, theme: e.target.value })} /></label>
    <button className="primary-button" type="submit">Capture Feedback</button>
  </FormPanelBody>;
}

function RoadmapForm({ form, setForm, onSubmit }: { form: RoadmapInput; setForm: (value: RoadmapInput) => void; onSubmit: (event: FormEvent<HTMLFormElement>) => Promise<void> }) {
  return <FormPanelBody onSubmit={onSubmit}>
    <label><span>Title</span><input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></label>
    <label><span>Objective</span><textarea rows={4} value={form.objective} onChange={(e) => setForm({ ...form, objective: e.target.value })} /></label>
    <label><span>Owner</span><input value={form.owner} onChange={(e) => setForm({ ...form, owner: e.target.value })} /></label>
    <button className="primary-button" type="submit">Add Roadmap Item</button>
  </FormPanelBody>;
}

function MetricCard({ label, value, hint }: { label: string; value: string; hint: string }) {
  return <article className="metric-card"><span>{label}</span><strong>{value}</strong><small>{hint}</small></article>;
}

function MetricStrip({ title, value, detail }: { title: string; value: string; detail: string }) {
  return <article className="metric-strip"><div><h4>{title}</h4><p>{detail}</p></div><strong>{value}</strong></article>;
}

function DataPanel({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return <section className="panel"><div className="panel-header"><div><h3>{title}</h3><p>{subtitle}</p></div></div><div className="stack">{children}</div></section>;
}

function FormPanel({ title, subtitle, children, onSubmit }: { title: string; subtitle: string; children: ReactNode; onSubmit?: (event: FormEvent<HTMLFormElement>) => void | Promise<void> }) {
  if (onSubmit) return <section className="panel"><div className="panel-header"><div><h3>{title}</h3><p>{subtitle}</p></div></div><form className="smartfix-form" onSubmit={onSubmit}>{children}</form></section>;
  return <section className="panel"><div className="panel-header"><div><h3>{title}</h3><p>{subtitle}</p></div></div>{children}</section>;
}

function FormPanelBody({ children, onSubmit }: { children: ReactNode; onSubmit: (event: FormEvent<HTMLFormElement>) => void | Promise<void> }) {
  return <form className="smartfix-form" onSubmit={onSubmit}>{children}</form>;
}

function ListRow({ title, meta, detail, badge }: { title: string; meta: string; detail: string; badge: string }) {
  return <article className="list-row"><div><div className="row-head"><h4>{title}</h4><span className="badge">{badge}</span></div><small>{meta}</small><p>{detail}</p></div></article>;
}

function AnalysisView({ analysis }: { analysis: Analysis }) {
  return <div className="analysis-view">
    <div className="analysis-hero"><span className="badge">{analysis.severity}</span><strong>{analysis.title}</strong><p>{analysis.summary}</p></div>
    <InfoList title="Probable root causes" items={analysis.root_causes} />
    <InfoList title="Recommended fixes" items={analysis.recommended_fixes} />
    <InfoList title="Follow-up questions" items={analysis.follow_up_questions} />
    <div className="confidence">Confidence {analysis.confidence}%</div>
  </div>;
}

function InfoList({ title, items }: { title: string; items: string[] }) {
  return <div><h4>{title}</h4><ul className="info-list">{items.map((item) => <li key={item}>{item}</li>)}</ul></div>;
}
