import type { FormEvent } from "react";
import { useState } from "react";

import { submitWidgetRequest } from "./lib/api";
import type { SubmissionType, WidgetSubmission, WidgetSubmissionInput } from "./lib/types";

const options: SubmissionType[] = ["support", "bug", "feedback"];
const initialForm: WidgetSubmissionInput = {
  submission_type: "support",
  customer_name: "Guest Customer",
  customer_email: "guest@example.com",
  subject: "Need help with roadmap access",
  message: "The invite link in the product roadmap email is already expired.",
  page_url: "http://127.0.0.1:9010/widget/",
  metadata: { source: "widget-preview", browser: "local-preview" },
};

export default function App() {
  const [form, setForm] = useState<WidgetSubmissionInput>(initialForm);
  const [result, setResult] = useState<WidgetSubmission | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      setResult(await submitWidgetRequest(form));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to send widget submission.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="widget-shell">
      <section className="widget-card">
        <div className="widget-head">
          <div>
            <span className="eyebrow">Embeddable Preview</span>
            <h1>QLEAP Widget</h1>
            <p>Collect support, bug, and feedback submissions directly from customers.</p>
          </div>
          <a className="ghost-link" href="http://127.0.0.1:9010/portal/">Portal</a>
        </div>

        {error && <div className="notice error">{error}</div>}
        {result && <div className="notice success">Submission #{result.id} stored as <strong>{result.submission_type}</strong>.</div>}

        <form className="widget-form" onSubmit={handleSubmit}>
          <label><span>Type</span><select value={form.submission_type} onChange={(e) => setForm({ ...form, submission_type: e.target.value as SubmissionType })}>{options.map((option) => <option key={option} value={option}>{option}</option>)}</select></label>
          <label><span>Name</span><input value={form.customer_name} onChange={(e) => setForm({ ...form, customer_name: e.target.value })} /></label>
          <label><span>Email</span><input value={form.customer_email} onChange={(e) => setForm({ ...form, customer_email: e.target.value })} /></label>
          <label><span>Subject</span><input value={form.subject} onChange={(e) => setForm({ ...form, subject: e.target.value })} /></label>
          <label><span>Message</span><textarea rows={5} value={form.message} onChange={(e) => setForm({ ...form, message: e.target.value })} /></label>
          <button className="primary-button" disabled={loading} type="submit">{loading ? "Sending..." : "Send to QLEAP"}</button>
        </form>
      </section>
    </div>
  );
}
