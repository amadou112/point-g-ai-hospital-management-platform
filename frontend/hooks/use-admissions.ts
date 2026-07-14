"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { Admission, AdmissionCreateInput } from "@/types/admission";

export function useActiveAdmissionForPatient(patientId: string | undefined) {
  return useQuery<{ items: Admission[]; total: number }>({
    queryKey: ["admissions", "active", patientId],
    queryFn: () =>
      api.get(`/admissions?status=admitted&patient_id=${patientId}&page=1&page_size=1`),
    enabled: Boolean(patientId),
  });
}

export function useCreateAdmission() {
  const queryClient = useQueryClient();
  return useMutation<Admission, unknown, AdmissionCreateInput>({
    mutationFn: (values) => api.post<Admission>("/admissions", values),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["beds"] });
      queryClient.invalidateQueries({ queryKey: ["admissions"] });
      queryClient.invalidateQueries({ queryKey: ["reports", "executive-summary"] });
    },
  });
}

export function useTransferAdmission() {
  const queryClient = useQueryClient();
  return useMutation<Admission, unknown, { admissionId: string; bedId: string }>({
    mutationFn: ({ admissionId, bedId }) =>
      api.post<Admission>(`/admissions/${admissionId}/transfer`, { bed_id: bedId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["beds"] });
      queryClient.invalidateQueries({ queryKey: ["admissions"] });
    },
  });
}

export function useDischargeAdmission() {
  const queryClient = useQueryClient();
  return useMutation<Admission, unknown, { admissionId: string; dischargeNotes?: string }>({
    mutationFn: ({ admissionId, dischargeNotes }) =>
      api.post<Admission>(`/admissions/${admissionId}/discharge`, {
        discharge_notes: dischargeNotes,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["beds"] });
      queryClient.invalidateQueries({ queryKey: ["admissions"] });
      queryClient.invalidateQueries({ queryKey: ["reports", "executive-summary"] });
    },
  });
}
