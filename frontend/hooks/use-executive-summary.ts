"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { ExecutiveSummary } from "@/types/dashboard";

export function useExecutiveSummary() {
  return useQuery<ExecutiveSummary>({
    queryKey: ["reports", "executive-summary"],
    queryFn: () => api.get<ExecutiveSummary>("/reports/executive-summary"),
  });
}
