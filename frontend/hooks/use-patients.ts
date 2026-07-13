"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { PaginatedPatients } from "@/types/patient";

export interface PatientsQuery {
  search?: string;
  page?: number;
  pageSize?: number;
}

export function usePatients({ search, page = 1, pageSize = 20 }: PatientsQuery) {
  const params = new URLSearchParams();
  if (search) params.set("search", search);
  params.set("page", String(page));
  params.set("page_size", String(pageSize));

  return useQuery<PaginatedPatients>({
    queryKey: ["patients", { search, page, pageSize }],
    queryFn: () => api.get<PaginatedPatients>(`/patients?${params.toString()}`),
    placeholderData: (previous) => previous,
  });
}
