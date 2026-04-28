import type { KnowledgeBaseArticle } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:9010/api";

export async function getKnowledgeBaseArticles(): Promise<KnowledgeBaseArticle[]> {
  const response = await fetch(`${API_BASE}/knowledge-base`);
  if (!response.ok) throw new Error("Unable to load portal content.");
  return response.json();
}

export async function getKnowledgeBaseArticle(slug: string): Promise<KnowledgeBaseArticle> {
  const response = await fetch(`${API_BASE}/knowledge-base/${slug}`);
  if (!response.ok) throw new Error("Unable to load the selected article.");
  return response.json();
}
