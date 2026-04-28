import type { Analysis, AuthResponse, Bug, BugInput, DashboardData, Feedback, FeedbackInput, QualificationReport, Roadmap, RoadmapInput, SmartFixPayload, Ticket, TicketInput, User } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:9010/api";
const TOKEN_KEY = "qleap-access-token";

export function getStoredToken(): string | null {
  return window.localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    window.localStorage.setItem(TOKEN_KEY, token);
  } else {
    window.localStorage.removeItem(TOKEN_KEY);
  }
}

export async function login(email: string, password: string): Promise<AuthResponse> {
  return postJson<AuthResponse>("/auth/login", { email, password }, "Login failed.", false);
}

export async function getCurrentUser(): Promise<User> {
  const response = await fetch(`${API_BASE}/auth/me`, { headers: buildHeaders(true) });
  if (!response.ok) throw new Error("Session expired.");
  return response.json();
}

export async function getDashboard(): Promise<DashboardData> {
  const response = await fetch(`${API_BASE}/dashboard`, { headers: buildHeaders(true) });
  if (!response.ok) throw new Error("Unable to load dashboard.");
  return response.json();
}

export async function getQualification(): Promise<QualificationReport> {
  const response = await fetch(`${API_BASE}/qualification`, { headers: buildHeaders(true) });
  if (!response.ok) throw new Error("Unable to load qualification report.");
  return response.json();
}

export async function createTicket(payload: TicketInput): Promise<Ticket> {
  return postJson<Ticket>("/tickets", payload, "Ticket creation failed.");
}

export async function createBug(payload: BugInput): Promise<Bug> {
  return postJson<Bug>("/bugs", payload, "Bug submission failed.");
}

export async function createFeedback(payload: FeedbackInput): Promise<Feedback> {
  return postJson<Feedback>("/feedback", payload, "Feedback creation failed.");
}

export async function createRoadmap(payload: RoadmapInput): Promise<Roadmap> {
  return postJson<Roadmap>("/roadmap", payload, "Roadmap creation failed.");
}

export async function previewSmartFix(payload: SmartFixPayload): Promise<Analysis> {
  return postJson<Analysis>("/ai/smartfix-preview", payload, "SmartFix failed.");
}

async function postJson<T>(path: string, payload: unknown, errorMessage: string, requiresAuth = true): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: buildHeaders(requiresAuth),
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    let detail = "";
    try {
      const body = await response.json();
      detail = body.detail ? ` ${body.detail}` : "";
    } catch {}
    throw new Error(`${errorMessage}${detail}`);
  }
  return response.json();
}

function buildHeaders(requiresAuth: boolean): HeadersInit {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (requiresAuth) {
    const token = getStoredToken();
    if (token) headers.Authorization = `Bearer ${token}`;
  }
  return headers;
}
