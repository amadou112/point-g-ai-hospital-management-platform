"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { Bed } from "@/types/bed";

export function useBeds() {
  return useQuery<Bed[]>({
    queryKey: ["beds"],
    queryFn: () => api.get<Bed[]>("/beds"),
    refetchInterval: 30_000,
  });
}
