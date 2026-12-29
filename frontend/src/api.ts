import {
  BlockAssessment,
  ChatResponse,
  HealthInfo,
  KBDocument,
  NationalSummary,
  StateAssessment,
  UserRole,
} from "./types";

const BASE = "/api";

async function jsonFetch<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    const detail = await res.text().catch(() => res.statusText);
    throw new Error(detail || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => jsonFetch<HealthInfo>(`${BASE}/health`),

  configureGemini: (apiKey: string, model?: string) =>
    jsonFetch<{ gemini_configured: boolean; engine_mode: "local" | "gemini"; gemini_model: string }>(
      `${BASE}/config/gemini`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ api_key: apiKey, model }),
      }
    ),

  chat: (message: string, sessionId: string, userRole: UserRole) =>
    jsonFetch<ChatResponse>(`${BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id: sessionId, user_role: userRole }),
    }),

  clearHistory: (sessionId: string) =>
    jsonFetch<{ deleted: number }>(`${BASE}/history/${encodeURIComponent(sessionId)}`, {
      method: "DELETE",
    }),

  overview: (year = 2025) =>
    jsonFetch<{ current: NationalSummary; history: NationalSummary[] }>(
      `${BASE}/overview?year=${year}`
    ),

  states: (year = 2025, region = "", category = "") => {
    const params = new URLSearchParams({ year: String(year) });
    if (region) params.set("region", region);
    if (category) params.set("category", category);
    return jsonFetch<{ year: number; count: number; states: StateAssessment[] }>(
      `${BASE}/states?${params.toString()}`
    );
  },

  stateDetail: (stateName: string, year = 2025) =>
    jsonFetch<{ state: StateAssessment; trend: StateAssessment[]; units: BlockAssessment[] }>(
      `${BASE}/states/${encodeURIComponent(stateName)}?year=${year}`
    ),

  units: (filters: { state?: string; district?: string; category?: string; search?: string } = {}) => {
    const params = new URLSearchParams();
    if (filters.state) params.set("state", filters.state);
    if (filters.district) params.set("district", filters.district);
    if (filters.category) params.set("category", filters.category);
    if (filters.search) params.set("search", filters.search);
    return jsonFetch<{ year: number; count: number; units: BlockAssessment[] }>(
      `${BASE}/units?${params.toString()}`
    );
  },

  knowledge: (query = "") =>
    jsonFetch<{ query: string; documents: KBDocument[] }>(
      `${BASE}/knowledge${query ? `?q=${encodeURIComponent(query)}` : ""}`
    ),

  exportCsvUrl: (params: Record<string, string | number>) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== "") qs.set(k, String(v));
    });
    return `${BASE}/export/csv?${qs.toString()}`;
  },

  templateUrl: () => `${BASE}/export/template`,

  importCsv: async (file: File) => {
    const form = new FormData();
    form.append("file", file);
    const res = await fetch(`${BASE}/import/csv`, { method: "POST", body: form });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || "Upload failed");
    }
    return res.json() as Promise<{ filename: string; imported: number; errors: string[] }>;
  },
};

export function categoryStyle(category: string): { bg: string; text: string; border: string; hex: string } {
  switch (category) {
    case "Safe":
      return { bg: "bg-emerald-50", text: "text-emerald-700", border: "border-emerald-200", hex: "#059669" };
    case "Semi-Critical":
      return { bg: "bg-amber-50", text: "text-amber-700", border: "border-amber-200", hex: "#D97706" };
    case "Critical":
      return { bg: "bg-orange-50", text: "text-orange-700", border: "border-orange-200", hex: "#EA580C" };
    case "Over-Exploited":
      return { bg: "bg-red-50", text: "text-red-700", border: "border-red-200", hex: "#DC2626" };
    case "Saline":
      return { bg: "bg-indigo-50", text: "text-indigo-700", border: "border-indigo-200", hex: "#6366F1" };
    default:
      return { bg: "bg-slate-100", text: "text-slate-700", border: "border-slate-200", hex: "#64748B" };
  }
}
