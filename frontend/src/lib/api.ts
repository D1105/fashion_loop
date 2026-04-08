import { Snapshot, SnapshotMeta, Trend, SpiralGraph } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function fetchJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}/api/v1${path}`, {
    next: { revalidate: 3600 },
  });
  if (!res.ok) {
    throw new Error(`API error ${res.status}: ${path}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getLatestSnapshot: () => fetchJSON<Snapshot>("/snapshots/latest"),
  listSnapshots: () => fetchJSON<SnapshotMeta[]>("/snapshots"),
  getSnapshot: (date: string) => fetchJSON<Snapshot>(`/snapshots/${date}`),
  listTrends: (category?: string) =>
    fetchJSON<Trend[]>(`/trends${category ? `?category=${category}` : ""}`),
  getTrend: (slug: string) =>
    fetchJSON<{ trend: Trend; history: unknown[] }>(`/trends/${slug}`),
  getSpiral: () => fetchJSON<SpiralGraph>("/spiral"),
  getTrendLineage: (slug: string) =>
    fetchJSON<{ trend: Trend; ancestors: Trend[]; descendants: Trend[] }>(
      `/spiral/${slug}`
    ),
};
