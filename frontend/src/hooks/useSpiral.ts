"use client";
import useSWR from "swr";
import { api } from "@/lib/api";
import type { SpiralGraph } from "@/lib/types";

export function useSpiral() {
  const { data, error, isLoading } = useSWR<SpiralGraph>("spiral", api.getSpiral, {
    revalidateOnFocus: false,
    dedupingInterval: 3_600_000,
  });

  return { graph: data ?? null, isLoading, error };
}
