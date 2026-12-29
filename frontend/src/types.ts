export type UserRole = "researcher" | "government";
export type ActiveTab = "chat" | "explorer" | "knowledge" | "widget";

export interface HealthInfo {
  status: string;
  app: string;
  version: string;
  engine_mode: "local" | "gemini";
  gemini_configured: boolean;
  gemini_model: string;
  language: string;
  audience: string[];
  db_counts: {
    national_years: number;
    states: number;
    assessment_units: number;
    kb_docs: number;
  };
}

export interface ChartSeries {
  key: string;
  label: string;
  color?: string;
  stack_id?: string;
}

export interface ChartSpec {
  id: string;
  type: "bar" | "line" | "pie" | "stacked_bar" | "composed";
  title: string;
  subtitle?: string;
  x_key: string;
  unit?: string;
  series: ChartSeries[];
  data: Record<string, unknown>[];
}

export interface TableSpec {
  title: string;
  columns: string[];
  rows: (string | number | null)[][];
  export_params?: Record<string, string | number>;
}

export interface Citation {
  title: string;
  source_type: string;
  excerpt?: string;
  year?: number;
}

export interface ChatResponse {
  session_id: string;
  answer: string;
  intent: string;
  engine_mode: "local" | "gemini";
  model_name?: string | null;
  provenance: string[];
  charts: ChartSpec[];
  table?: TableSpec | null;
  citations: Citation[];
  follow_ups: string[];
  metrics?: Record<string, string | number> | null;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  user_role: UserRole;
  engine_mode?: "local" | "gemini";
  model_name?: string | null;
  intent?: string;
  provenance?: string[];
  charts?: ChartSpec[];
  table?: TableSpec | null;
  citations?: Citation[];
  follow_ups?: string[];
  metrics?: Record<string, string | number> | null;
  timestamp: string;
}

export interface NationalSummary {
  year: number;
  total_recharge_bcm: number;
  extractable_bcm: number;
  extraction_bcm: number;
  extraction_irrigation_bcm: number;
  extraction_domestic_bcm: number;
  extraction_industrial_bcm: number;
  soe_pct: number;
  total_units: number;
  safe_units: number;
  semi_critical_units: number;
  critical_units: number;
  over_exploited_units: number;
  saline_units: number;
  source_type: string;
  source_label: string;
}

export interface StateAssessment {
  id: number;
  state_name: string;
  state_code: string;
  region: string;
  year: number;
  recharge_bcm: number;
  extractable_bcm: number;
  extraction_bcm: number;
  irrigation_pct: number;
  domestic_pct: number;
  industrial_pct: number;
  soe_pct: number;
  category: string;
  total_units: number;
  safe_units: number;
  semi_critical_units: number;
  critical_units: number;
  over_exploited_units: number;
  saline_units: number;
  aquifer_type: string;
  source_type: string;
  source_label: string;
}

export interface BlockAssessment {
  id: number;
  state_name: string;
  district_name: string;
  unit_name: string;
  unit_type: string;
  year: number;
  recharge_ham: number;
  extractable_ham: number;
  extraction_ham: number;
  soe_pct: number;
  category: string;
  rainfall_mm: number | null;
  water_level_pre_m: number | null;
  water_level_post_m: number | null;
  aquifer_type: string | null;
  source_type: string;
  source_label: string;
}

export interface KBDocument {
  id: string;
  title: string;
  category: string;
  year: number;
  source_type: string;
  tags?: string[];
  content: string;
  score?: number;
}
