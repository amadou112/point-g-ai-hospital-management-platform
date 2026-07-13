"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { Patient, PatientFormValues } from "@/types/patient";

export function useCreatePatient() {
  const queryClient = useQueryClient();

  return useMutation<Patient, unknown, { values: PatientFormValues; force?: boolean }>({
    mutationFn: ({ values, force }) =>
      api.post<Patient>(`/patients${force ? "?force=true" : ""}`, values),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["patients"] });
    },
  });
}
