"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { AuthenticatedUser } from "@/types/auth";

export function useCurrentUser() {
  return useQuery<AuthenticatedUser>({
    queryKey: ["auth", "me"],
    queryFn: () => api.get<AuthenticatedUser>("/auth/me"),
    retry: false,
  });
}
