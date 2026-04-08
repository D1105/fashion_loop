"use client";
import useSWR from "swr";
import { api } from "@/lib/api";
import type { Snapshot } from "@/lib/types";

const fetcher = () => api.getLatestSnapshot();

export function useTrends() {
  const { data, error, isLoading } = useSWR<Snapshot>("latest-snapshot", fetcher, {
    revalidateOnFocus: false,
    dedupingInterval: 3_600_000, // 1 hour
  });

  return {
    snapshot: data ?? null,
    trends: data?.trends ?? [],
    isLoading,
    error,
  };
}
