import type { WidgetSubmission, WidgetSubmissionInput } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:9010/api";

export async function submitWidgetRequest(payload: WidgetSubmissionInput): Promise<WidgetSubmission> {
  const response = await fetch(`${API_BASE}/widget/submissions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error("Widget submission failed.");
  return response.json();
}
