export type Category = "CLOTHING" | "ACCESSORY" | "JEWELRY" | "GENERAL";

export type Phase =
  | "INNOVATORS"
  | "EARLY_ADOPTERS"
  | "EARLY_MAJORITY"
  | "LATE_MAJORITY"
  | "LAGGARDS";

export interface Trend {
  id: string;
  name: string;
  slug: string;
  category: Category;
  description: string;
  parent_id: string | null;
  transformation_note: string | null;
  first_seen_date: string;
  tags: string[];
}

export interface TrendSnapshot {
  id: string;
  trend_id: string;
  snapshot_date: string;
  phase: Phase;
  phase_score: number; // 0–1, x-position on bell curve
  momentum_score: number; // signed float
  adoption_index: number; // 0–100
  signal_volume: number;
  is_bubble: boolean;
  bubble_confidence: number;
  sources: string[];
  raw_signals: Record<string, unknown>;
  // Joined from Trend
  trend_name: string | null;
  trend_slug: string | null;
  trend_category: Category | null;
  trend_description: string | null;
  trend_tags: string[];
  trend_parent_id: string | null;
}

export interface Snapshot {
  id: string;
  snapshot_date: string;
  label: string;
  editorial_note: string;
  trends: TrendSnapshot[];
}

export interface SnapshotMeta {
  id: string;
  snapshot_date: string;
  label: string;
  trend_count: number;
}

export interface LineageEdge {
  parent_slug: string;
  child_slug: string;
  transformation_note: string | null;
}

export interface SpiralGraph {
  nodes: Trend[];
  edges: LineageEdge[];
}

export const CATEGORY_COLORS: Record<Category, string> = {
  CLOTHING: "#C4A882",
  ACCESSORY: "#8BA5A0",
  JEWELRY: "#B8A9C9",
  GENERAL: "#FAFAF8",
};

export const PHASE_LABELS: Record<Phase, string> = {
  INNOVATORS: "Innovators",
  EARLY_ADOPTERS: "Early Adopters",
  EARLY_MAJORITY: "Early Majority",
  LATE_MAJORITY: "Late Majority",
  LAGGARDS: "Laggards",
};

export const PHASE_X_CENTER: Record<Phase, number> = {
  INNOVATORS: 0.08,
  EARLY_ADOPTERS: 0.25,
  EARLY_MAJORITY: 0.50,
  LATE_MAJORITY: 0.75,
  LAGGARDS: 0.92,
};
