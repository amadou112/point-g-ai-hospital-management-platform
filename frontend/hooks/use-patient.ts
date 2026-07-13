"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { Patient } from "@/types/patient";

export function usePatient(id: string) {
  return useQuery<Patient>({
    queryKey: ["patients", id],
    queryFn: () => api.get<Patient>(`/patients/${id}`),
    enabled: Boolean(id),
  });
}
